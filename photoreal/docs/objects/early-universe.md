# Early universe: fly outward, back in time (23 Dec 2026)

**In one paragraph.** There is now one seeded universe in code. Any place, at any cosmic time, can be asked for directly: no box edges, no repeats, no stored history. Matter, haloes, mergers, galaxies, gas and light all follow from the seed. The same galaxy is a smudge in the deep field, a point in the web and a marched disc close up. Without tuning to them, its galaxy counts match Hubble's within about 30% between magnitudes 23 and 27. The weakest parts are halo clustering (10 to 35% low in bias), faint counts (about half the measured number at magnitude 28 and beyond, a mass limit) and everything before the first galaxies, which nobody has seen.

**Labels.** READ = full text. ABSTRACT = abstract or an excerpt of the paper returned by a search. SECONDHAND = quoted by another paper or page. DERIVED = my own calculation. PRIOR = from memory. **This machine could not open arXiv or any paper site, only a search tool. So no paper here is READ, and every formula typed from memory is PRIOR**, tested numerically where a known answer exists. The first job for a later pass is to check the PRIOR formulas against their papers.

Code: `photoreal/tools/objects/early-universe/`. Pictures: branch `cloud/early-universe-images`.

## 1. What is measured, simulated, or a guess

| Age | Redshift | Status |
|---|---|---|
| 1 billion years to now | below 6 | Measured well: counts, sizes, star formation, gas in the brighter galaxies |
| 300 million to 1 billion years | 6 to 14.4 | Measured since 2022, small samples. Light yes, masses and dust uncertain |
| 100 to 300 million years | 14.4 to 30 | Simulated only. One disputed or upper-limit measurement at a time |
| 0.4 to 100 million years | 30 to 1100 | Known physics, never seen. The 21 cm signal is a calculation |
| 372,000 years | 1090 | Measured superbly (microwave background) |

## 2. Literature

### 2.1 Galaxies
| # | Finding used | Source | Label |
|---|---|---|---|
| 1 | From z = 9 to 14.5 the ultraviolet luminosity function evolves evenly, with no sign of a sudden change; possibly a tenfold drop from 14.5 to 17 | "Too many or too bright?", [2610.12121](https://arxiv.org/abs/2610.12121) | ABSTRACT |
| 2 | JADES counts at z ≳ 9: Schechter M* = −20.32, double power law −20.54 in the first bin | [2501.00984](https://arxiv.org/pdf/2501.00984) | ABSTRACT |
| 3 | PRIMER counts z = 9 to 15; steeper fall hinted at z = 14.5; log ρ_UV about 25.1 at z = 10 | Donnan+ 2024, [2403.03171](https://arxiv.org/html/2403.03171v3) | ABSTRACT (table excerpt was garbled) |
| 4 | GLIMPSE reaches the faintest galaxies at z = 9 to 15 | [2509.24881](https://arxiv.org/pdf/2509.24881) | ABSTRACT |
| 5 | Bright galaxies more common than expected at z > 9 | UNCOVER, [2312.05030](https://arxiv.org/pdf/2312.05030) | ABSTRACT |
| 6 | MoM-z14: z = 14.44, M_UV = −20.2, radius 74 pc, axis ratio 0.25, strong nitrogen | [2505.11263](https://arxiv.org/abs/2505.11263) | ABSTRACT |
| 7 | JADES-GS-z14-0: M_UV about −21; oxygen line at z = 14.18 | [2608.19007](https://arxiv.org/pdf/2608.19007) and others | SECONDHAND |
| 8 | Sizes z = 3 to 9: mass slope 0.215, scatter 0.17 to 0.19 dex, both constant; smaller at higher z | Allen+ 2025, [2410.16354](https://arxiv.org/html/2410.16354v1) | ABSTRACT, SECONDHAND |
| 9 | Near-infrared sizes: 6.0 (1+z)^−0.92 kpc at 5×10¹⁰ M☉ since z = 3 | [2605.31415](https://arxiv.org/pdf/2605.31415) | ABSTRACT |
| 10 | Clumpy share: about 70% at z = 2.75, 10% at 7.75, above 10⁹ M☉; clumps hold 15 to 20% of the near-ultraviolet light | de la Vega+, [2508.14972](https://arxiv.org/abs/2508.14972) | ABSTRACT |
| 11 | Clump masses: slope about −2 (flatter in massive galaxies) | CANUCS, [2509.25363](https://arxiv.org/pdf/2509.25363) | ABSTRACT |
| 12 | Another sample finds slope −1.5 | [2601.15965](https://arxiv.org/html/2601.15965v1) | ABSTRACT |
| 13 | Clumps switch origin with mass | [2610.28515](https://arxiv.org/pdf/2610.28515) | ABSTRACT |
| 14 | Bar share falls from 0.16 at z = 1 to 0.07 at z = 4 | [2510.07407](https://arxiv.org/html/2510.07407v2) | ABSTRACT |
| 15 | Bars 25% (z = 0.5 to 1) to 3% (z = 3 to 4), lower limits | Galaxy Zoo, [2505.01421](https://arxiv.org/abs/2505.01421) | ABSTRACT |
| 16 | Bars seen to z about 4, often with neighbours | Guo+, [2409.06100](https://arxiv.org/abs/2409.06100) | ABSTRACT |
| 17 | Spiral share seen: 43% at z = 1, 4% at 3; perhaps 40% throughout once blur is undone | [2312.12389](https://arxiv.org/pdf/2312.12389) | ABSTRACT |
| 18 | Disc height peaks at 0.84 kpc at z = 1.25; length to height 2.7 above z = 1.5, 4.0 today | [2601.04988](https://arxiv.org/abs/2601.04988v1) | ABSTRACT |
| 19 | A rival value: 0.25 kpc at z = 1 to 3, so early thin discs | [2601.03339](https://arxiv.org/html/2601.03339v1) | ABSTRACT |
| 20 | Quiet galaxies: 25% at z = 3 to 4, 2% at 5 to 7 (10^9.5 to 10^10.5 M☉) | "Cosmic Stillness", [2412.11861](https://www.arxiv.org/abs/2412.11861) | ABSTRACT |
| 21 | Fewer quiet massive galaxies than others claim, by 0.1 to 0.7 dex | COSMOS-Web, [2511.05259](https://arxiv.org/abs/2511.05259v1) | ABSTRACT |
| 22 | Halo-to-star link to z = 12; efficiency does not change in one direction only | [A&A 702, A163](https://www.aanda.org/10.1051/0004-6361/202553828), [A&A 695, A20](https://www.aanda.org/10.1051/0004-6361/202452570) | ABSTRACT |
| 23 | Star formation against mass and time, 0 < z < 6 | Popesso+ 2023, [2203.10487](https://arxiv.org/abs/2203.10487) | ABSTRACT |
| 24 | Dusty giants: stellar light 78% wider than the dust at 870 μm; dust as compact as the old stars | ALESS-JWST, [2407.15846](https://ar5iv.labs.arxiv.org/html/2407.15846), [2406.03544](https://arxiv.org/pdf/2406.03544) | ABSTRACT |

### 2.2 Black holes, first stars, gas between galaxies
| # | Finding used | Source | Label |
|---|---|---|---|
| 25 | Compact red sources follow a bell curve in log cosmic time, peak near z = 6.5, density 10⁻⁵ to 10⁻⁴ per cMpc³ | Inayoshi 2025, [2503.05537](https://arxiv.org/html/2503.05537v2) and later papers | ABSTRACT, SECONDHAND |
| 26 | Read as accreting black holes inside dense gas, 5000 to 6000 K outside | [2512.04208](https://arxiv.org/abs/2512.04208v1), [ae2bdf](https://iopscience.iop.org/article/10.3847/1538-4357/ae2bdf) | ABSTRACT |
| 27 | On for about 1% of the time, some 10 million years | [2601.20929](https://arxiv.org/abs/2601.20929) | ABSTRACT |
| 28 | Quasar counts z = 0 to 7 | Shen+ 2020, [2001.02696](https://arxiv.org/abs/2001.02696) | ABSTRACT |
| 29 | Quasar halos in Lyman-alpha: average reach 80 kpc, rare ones beyond 100 | QSO MUSEUM, [1808.10857](https://ar5iv.labs.arxiv.org/html/1808.10857), [2507.16898](https://arxiv.org/pdf/2507.16898) | ABSTRACT |
| 30 | First stars: haloes of 10⁵ to 10⁷ M☉, small clusters, mass function flat in log mass | Klessen & Glover 2023, [2303.12500](https://arxiv.org/pdf/2303.12500) | ABSTRACT |
| 31 | One such star ionises 2.5 to 5 kpc | Whalen+ 2004 as quoted by [astro-ph/0310283](https://ar5iv.labs.arxiv.org/html/astro-ph/0310283) and follow-ups | SECONDHAND |
| 32 | Neutral share and bubble sizes z = 7 to 12 | Umeda+ 2024, [2306.00487](https://arxiv.org/pdf/2306.00487) | ABSTRACT |
| 33 | Lyman-alpha seen at z = 13; bubble 0.1 to 0.2 proper Mpc | Witstok+ 2025, [2408.16608](https://arxiv.org/pdf/2408.16608), [2603.18775](https://arxiv.org/abs/2603.18775) | ABSTRACT |
| 34 | Hydrogen fully ionised by z = 5.3 | Bosman+ 2022, [2108.03699](https://arxiv.org/abs/2108.03699) | ABSTRACT |
| 35 | 21 cm dip between −201 and −68 mK, at z about 10 to 16 | [2508.13761](https://arxiv.org/html/2508.13761v2) | ABSTRACT |
| 36 | Lyman-alpha photons set the timing of that dip | [2506.12827](https://arxiv.org/html/2506.12827v2) | ABSTRACT |

### 2.3 Matter, haloes, clusters
| # | Finding used | Source | Label |
|---|---|---|---|
| 37 | Haloes and merger trees from displaced matter without a simulation; mergers good to 20% | PINOCCHIO, [astro-ph/0109323](https://ar5iv.labs.arxiv.org/html/astro-ph/0109323), [0109324](https://ar5iv.labs.arxiv.org/html/astro-ph/0109324) | ABSTRACT |
| 38 | Higher displacement order helps halo positions | [1605.04788](https://arxiv.org/pdf/1605.04788) | ABSTRACT |
| 39 | Comparison of fast halo methods | [1605.07752](https://arxiv.org/pdf/1605.07752) | ABSTRACT |
| 40 | One endless white-noise field on a 50-level octree | Panphasia, [1306.5968](https://ar5iv.arxiv.org/html/1306.5968), [1306.5771](https://ar5iv.arxiv.org/html/1306.5771) | ABSTRACT |
| 41 | Blend of second order and spherical collapse sharpens threads | ALPT [1212.3514](https://arxiv.org/pdf/1212.3514), MUSCLE [1503.07534](https://ar5iv.labs.arxiv.org/html/1503.07534) | ABSTRACT |
| 42 | Protoclusters: 13, 9, 6.4 cMpc wide at z = 2 for Coma, Virgo, Fornax types; 19, 13, 9.6 at z = 5 | Chiang+ 2013, [1310.2938](https://arxiv.org/pdf/1310.2938) | ABSTRACT |
| 43 | A mature cluster core already at z = 7.88 | [2507.06284](https://arxiv.org/pdf/2507.06284) | ABSTRACT |
| 44 | Web mass and volume shares, halo and filament profiles | our own `dark-matter.md` | SECONDHAND |

Formulas typed from memory (PRIOR) and how they were tested: Eisenstein & Hu 1998 transfer function (σ₈, correlation function of the made field); Sheth & Tormen and Tinker+ 2008, 2010 fits (agree with each other within 15%); Moster+ 2013 halo-to-star link (its z = 0 row equals the READ row in `dark-matter.md`); Tacconi+ 2018 gas; Whitaker+ 2017 dust; Fakhouri+ 2010 growth; Bouwens+ 2021 counts; Becker+ 2013 forest; Peebles recombination (x_e, 9.3 K at z = 20); Barkana & Loeb and Furlanetto for 21 cm; Boylan-Kolchin+ 2008 merger times.

## 3. How others draw it

| # | Work | What makes it look good, and cost if given | What we take, what is wrong | Label |
|---|---|---|---|---|
| R1 | Kaehler, Hahn & Abel 2012, [1208.3206](https://arxiv.org/abs/1208.3206) | Matter as a folding sheet: threads and voids stay crisp, no grain | Splat width from local stretching of the sheet | ABSTRACT |
| R2 | Kaehler 2016, [1612.09491](https://arxiv.org/pdf/1612.09491v1) | Same on a GPU cluster; heavy for many tetrahedra | Reason not to draw tetrahedra live | ABSTRACT |
| R3 | Shandarin, [1412.5197](https://arxiv.org/pdf/1412.5197) | The sheet counts overlapping streams | Several streams just add | ABSTRACT |
| R4 | Phase-space structure, [1302.0236](https://arxiv.org/abs/1302.0236) | Folds mark walls | Same | ABSTRACT |
| R5 | IllustrisTNG image service, [1812.05609](https://arxiv.org/pdf/1812.05609) | Kernels that adapt to density | Same idea, analytic size | ABSTRACT |
| R6 | ArepoVTK, [project page](https://github.com/dnelson/ArepoVTK) | True ray march through gas cells; "not interactive" | March only near scenes | ABSTRACT |
| R7 | Interactive web volume study, [VisAstro 2020](https://www.sci.utah.edu/~beiwang/visastro2020/VisAstro2020-CosmicWeb.pdf) | One transfer function per question | Labelled gas view, hue for heat | ABSTRACT |
| R8 | Visualization in Astrophysics survey, [2106.00152](https://arxiv.org/pdf/2106.00152) | Overview of tools and domes | Level of detail by scale | ABSTRACT |
| R9 | OpenSpace, Gaia Sky, [2207.13706](https://pdf.arxiv.org/pdf/2207.13706), [paper](https://vcg.iwr.uni-heidelberg.de/static/publications/Sagrista2019gaiaSky.pdf) | Scene frames that keep precision; octree by brightness | Cell integers plus offset | ABSTRACT |
| R10 | Astera in Unreal Engine, [2010.02942](https://arxiv.org/abs/2010.02942v2) | Survey pictures on simulated haloes | Shows why photographs as sprites fail close up | ABSTRACT |
| R11 | Gaia Sky galaxy generator, [post](https://gaiasky.space/news/2025/galaxy-generation/) | Stars, gas, dust and nebulae as channels | Same split, ours tied to physics | ABSTRACT |
| R12 | Vidal, "Visualizing the Cosmos", [SIGGRAPH 2015](https://history.siggraph.org/wp-content/uploads/2022/10/2015-Talks-Vidal_Visualizing-the-Cosmos_-a-Procedural-Approach.pdf) | Fractal texture for the far universe | Looks right, clusters wrongly: we need true power | ABSTRACT |
| R13 | Kaehler & Abel first stars and domes, [KIPAC](https://kavlifoundation.org/news/kipac-wild-rides-through-dark-domes) | Ionised gas blue, front as a lit skin | Skin and fog in the bubble view | ABSTRACT |
| R14 | Kaehler's GPU volume work on such data, [0708.0961](https://www.arxiv.org/abs/0708.0961) | Shader volume rendering of particles | March with early exit | ABSTRACT |
| R15 | Thesan and Lumina films, [Harvard](https://news.harvard.edu/gazette/story/2022/03/simulations-show-formation-of-universes-first-light), [MIT 2026](https://news.mit.edu/2026/watch-universe-emerge-from-dark-ages-with-lumina-1026) | Bubbles opening, colour by process | Time runs in place; we also need it along the flight | ABSTRACT |
| R16 | Snyder+ mock deep fields, [2211.09677](https://ar5iv.labs.arxiv.org/html/2211.09677) | Real survey bands; but a box repeated along the line | Ours has no repeats | ABSTRACT |
| R17 | Semi-analytic light cones, [2206.13521](https://arxiv.org/abs/2206.13521) | 132 arcmin² fields to z about 12 | Check on clustering in cones | ABSTRACT |

**What procedural versions usually get wrong:** noise instead of real clustering; a box with edges or repeats; galaxies as billboards that change on arrival; early galaxies as small copies of today's spirals; a blue "first star" with no reason for the colour; darkness hidden instead of explained.

## 4. The design

### 4.1 Three clocks, one function
Everything is `f(seed, place, cosmic time)`. The clock setting only decides which time a place is asked for.

| Setting | Time used for an object at comoving distance X from the camera |
|---|---|
| 1. Now everywhere | t_scene |
| 2. Light takes time, clock running | t_camera − light time over X. Flying towards an object at speed raises this, so it ages before our eyes |
| 3. Light takes time, clock stopped | X measured from *home*, not from the camera: z = z(X). The scene is a fixed picture in depth, and flying outward is flying back |

Settings 2 and 3 share code: a retarded time per object, with a different origin. In 3, each galaxy has one age forever, so nothing needs updating in flight. That makes it the cheapest mode as well as the richest.

### 4.2 The web (`web.py`)
1. **Noise.** Octave bands. Band b has a lattice of spacing 512/2^b cMpc and hashed Gaussian noise addressed by 64-bit integers. Band windows sum exactly to one.
2. **Kernels of finite reach** (28 cells) turn the noise into density and displacement. A box and its neighbour agree to 10⁻⁵ of the field's rms, whatever the order. Distant pull arrives through coarse bands. **Exact** apart from kernel cut-off.
3. **Motion.** x = q + D(t)ψ₁ + D₂(t)ψ₂. ψ₂ drops tides beyond 20 of its cells. **Approximate.**
4. **Haloes** are peaks of the field smoothed over a ladder of radii (each step doubles the mass). A peak collapses when growth D reaches an ellipsoidal barrier. So each halo stores the D at which it forms and the D at which a larger patch swallows it.
5. **Trees from geometry.** A patch whose centre lies in a larger patch that collapses later is its past. The largest child is the same galaxy, earlier; the others become satellites with an orbit that shrinks, then merge. No history is stored.
6. **Names.** A galaxy is named by the lattice address of its last patch. Finer levels add earlier chapters of the same line and leave the name alone.

### 4.3 The galaxy (`galaxies.py`), until `cloud/galaxy-census` arrives
That branch did not exist while this was written. Hand-over: halo mass and growth rate at time t, plus infall time for satellites. Stellar mass is a published function of halo mass and redshift. Star formation is its *exact time derivative* along the halo's path, so the two cannot disagree. Bursts and quasar episodes are seeded bumps on the time axis. Rotation against random motion decides clumps, thickness, bars and arms. One factor is fitted rather than explained: up to 3 times more efficient star formation above z about 11, which the Webb counts ask for.

### 4.4 Light on its way (`light.py`, `gas.py`)
Star spectra are the repository's own table, so near and far agree. Included: redshift, (1+z)⁴ dimming, angular size (largest distance at z = 1.59), hydrogen lines and continuum on the way, damping by neutral gas, dust, quasar and compact red spectra. **Bands covered in code: 0.1 to 1000 μm for stars and dust absorption, and 21 cm. Not built: dust glow, X-ray and radio of these galaxies**; the full-spectrum tables of the renderer should supply them.

### 4.5 `deep-field.ts` as the far level
It stops at z = 8.8, has one 29.8 magnitude limit, and fits one patch. Plan:
1. Keep its measured counts as the *target*, not as the source of objects.
2. Beyond the live radius, bake per sky cell (about 1 arcmin, HEALPix-like) a list from the light cone of §4.2, sorted by brightness.
3. Below the halo limit of the cone, add its present random draw, with the missing number only. Our cone gives what is missing: about 15% at magnitude 24 to 27, 28% at 27 to 28, 45% beyond. Give those faint ones the positions of web cells, so they cluster.
4. On approach, replace a baked entry by the same named galaxy. Its flux is identical because both call one record.

### 4.6 The flight (`flight.py`)
730 frames from home to z about 11, then 190 through the dark ages to z = 1150, in one unbroken line. Speed: about 1 Mpc a frame at six stops, up to 141 Mpc a frame between them, with galaxies drawn as true streaks. At speed the gas is shown as its even mean, because separate frames of it flash (20% of full brightness, unsafe to watch); it melts in and out over half a second. The clip opens by pulling back from the present-day galaxy of the ten-ages sheet; that opening is one still, scaled, then a dissolve, not a true turn of the camera. At a constant speed the whole trip at 24 frames a second would need 13,800 Mpc / 1 Mpc = 9.6 minutes, or structures would flash past in under half a second.

**Eye and camera.** In the stopped clock mode a traveller at rest with local space sees nearby galaxies almost unshifted, so eye and shifting camera agree nearby. They differ for the view *from home*: `eye_and_camera.png`. By eye, z = 3 is dim yellow-green (hydrogen eats the blue), z = 5 is deep red, and z = 8 is black. Beyond the first stars an eye sees nothing until the sky itself glows, near z = 300 (800 K, dull red). There the view shows hydrogen at 21 cm, labelled as such.

**Joining `cloud/cmb`.** That branch appeared while this job ran, and it uses our noise bit for bit: same hash, seed, lattices and band windows. So the matter that ripples the first light is the matter our galaxies grow from. **Do not change `white_noise`, `_window2`, `TOP` or the seed on one side only**; both branches' tests should compare one shared cell. Their amplitude is 1.6% higher than ours (σ₈ 0.823 against 0.810); one of the two must give way. The end of our clip is still a plain glow at the right temperature. Its real ending is their march of the last scattering layer, taken over from about 3 Gpc before the wall.

## 5. Checks against published numbers

| Check | Result |
|---|---|
| Age, last scattering, turnover of angular size | 13.79 Gyr; 372,000 years; z = 1.59 |
| Free electrons at z = 1100, 200 | 0.144; 3.4×10⁻⁴ |
| Correlation function of the field, 0 to 32 Mpc | within 1% to 16 Mpc, 7% low at 32 (one box) |
| Seams between boxes | under 2×10⁻⁵ |
| Halo counts, 10^10 to 10^13.3 M☉, z = 0 to 10, against Sheth & Tormen | mean about 1.0, single bins mostly 0.6 to 1.6; 2 to 2.5 times too many at z = 6 to 10 in the smallest box (`results/halo_counts_*.txt`). The pattern repeats per lattice level |
| Halo speeds | 277, 265, 159 km/s at z = 0, 1, 4; linear theory 297, 269, 180 (before the last change to the trees, which does not touch speeds) |
| Halo bias | 9% low at 4×10¹⁴ M☉ today, 15 to 35% low at smaller masses and at z = 1 and 4 (`results/bias.txt`). **A real shortfall** |
| Ultraviolet luminosity function | within about 0.3 dex of Bouwens+ (PRIOR) from M = −17 to −21 at z = 4 to 8; bright end too rich at −22 by 0.5 to 0.9 dex |
| Star formation density, log M☉/yr/cMpc³ | −1.5, −1.3, −1.4, −1.8, −2.3, −2.8 at z = 0, 2, 4, 6, 8, 10 |
| Counts at 0.6 μm per arcmin² | ratio to measured 2.04, 1.28, 0.83, 0.91, 0.85, 0.72, 0.52, 0.58 for each magnitude from 22 to 30 (`results/counts.txt`). One small field; the first bin holds only 11 galaxies. An earlier run, before a double-counting bug in the trees was fixed, looked better (within 10% at 23 to 26); that was partly luck |
| Reionisation | half done at z = 6.3, complete near 5.4; optical depth 0.045 (Planck 0.054 ± 0.007, so 1.3σ low) |
| 21 cm | −41 mK at z = 88; −54 mK at z = 14.5, just shallower than the published range |
| First star's bubble | 2.8 kpc median (published 2.5 to 5) |
| Light sent out by the march without dust | equals the record within 10% (unit test) |

Not checked: group sizes and richness, two-halo clustering of galaxies by type, quasar counts, compact red source counts beyond an order of magnitude, bar shares against the table above.

## 6. What early objects need from the present renderer

| Object | Drawn here with | The live galaxy, nebula and star models lack |
|---|---|---|
| Clumpy thick disc | record + clumps with orbits, births and deaths | discs with height near 0.3 of their length; giant clumps; bent, lopsided midplanes |
| Dusty giant | the same, deep column | stars buried inside dust, column over 50 magnitudes, stable steps in thick gas |
| Compact starburst, dwarf | the same | sizes of 0.1 to 1 kpc; metal-poor nebula colours |
| Quasar and halo | lit block of web gas in two cones | gas outside galaxies as a field; Lyman-alpha; shadow of the torus |
| Compact red source | spectrum only, in the deep field | a close view (not made); belongs with the compact object work |
| First galaxy in its bubble | photon counting in web gas | ionised and neutral gas between galaxies |
| First stars, first explosion | same march, metal-free colours | 100,000 K stars, helium lines, two-photon light, ejecta shells |

## 7. What we must build

Existing code was read on `cloud/octree-base`. Costs are operation counts, not timings.

| # | Piece | In our code now | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest good version, and better |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Cosmic time and distance table | `angularDistance` in `deep-field.ts:73` (Ωm 0.3, no radiation) | one shared table: z, t, distance, D, D₂, temperature, ionised share | constants | 512 × 8 floats, 16 kB | 1 read | everywhere | none | table; same |
| 2 | Clock setting | none | retarded time per object | mode, home, camera | 32 B | 5 operations an object | everywhere | 1 | as §4.1 |
| 3 | Web tiles | none | noise, kernels, ψ₁ and ψ₂ in octree cells above the galaxy level | seed, cell integers | 64³ tile, 3 half floats: 1.6 MB; ψ₂ on every fourth cell: 25 kB | per band 4 transforms of 128³: about 9×10⁸ operations a tile, done once | beyond 1 Mpc | nested frames | 3 bands per tile, coarser ones interpolated from the parent; all bands |
| 4 | Halo list and trees | none | peaks, barrier, linking | tile | 48 B a halo; a 64 cMpc block to 10¹¹ M☉ holds a few thousand: about 200 kB | 4 smoothings of the tile (4×10⁹ operations), then 27 compares a cell | beyond 1 Mpc | 3 | CPU worker, one tile at a time; GPU |
| 5 | Galaxy record | `surprise.ts`, `galaxy-model.ts` | one function of name, halo, time | 4 | 64 B live, not stored when far | about 300 operations | everywhere | census | `galaxies.py`; census version |
| 6 | Far level | `deep-field.ts`, `light-cone.ts` | baked cone lists that keep names | 4, 5 | 16 B an entry; 8000 per 2.6 arcmin² to our limit. A 40° view cannot hold them all: about 10⁵ brightest plus a mean | 1 splat each | beyond 200 Mpc | 5 | bright ones placed, rest as mean light; clustered mean |
| 7 | Hand-over far to near | none | flux match, stamp to clumps to march | 5, 6 | none | same record, 3 drawings | 1 px, 5 px, 150 px across | 5, 6 | cross-fade at equal flux |
| 8 | Clumpy, thick, buried discs | dust and gas fields, `physics/disc.ts` | clump list (26 × 24 B), thickness, bend, burial | 5 | 0.6 kB a galaxy | clump part: 26 distance tests a sample, about 2 full evaluations | under 150 px and up | 5 | in the existing march; clump tiles so far ones are skipped |
| 9 | Web gas in the march | none | density from displaced tiles as a coarse field, with heat | 3, 4 | 128³ × 2 half floats: 8 MB | 60 to 100 steps, 1 read each, at quarter size | whole-sky views | 3 | splats of tile points, labelled view; marched |
| 10 | Bubbles and 21 cm | none | ionisation growth factor per web cell | 3 | one half float per cell of tile 3 | 10 smoothings, once | z above 5 | 3 | static field against D(t), so growth costs one compare |
| 11 | Lit gas around a source | `gas/ionisation.ts` inside galaxies | front radius map per source | gas, photons | 128 × 256 half floats: 64 kB | 700 steps for each of 32,768 directions, once; then 1 read a step | near first stars, quasars | 9 | one source; several |
| 12 | Light on its way | exponential forest in `response()`, `deep-field.ts:46` | table of hydrogen loss by band and z | 1 | 64 × 32 floats, 8 kB | 1 read an object | z above 1.5 | 1 | mean loss; one line of sight each |
| 13 | Dark ages and the last glow | none | black-body sky at T(z), 21 cm field | 1, 3 | none | 20 to 30 reads a pixel | z above 14 | `cloud/cmb` | clip version; plasma from `cloud/cmb` |

**Build order:** 1, 2, 5 (behind a switch), 3, 4, 6 and 7 together (first flight with true galaxies), 12, 8, 9, 10, 11, 13.

**Levels and live objects**

| Level | Spacing | Smallest halo | Reach around the camera | Tiles of 64³ |
|---|---|---|---|---|
| 7 | 4 cMpc | 1.7×10¹⁴ M☉ | 1000 Mpc | about 500 |
| 9 | 1 cMpc | 2.6×10¹² | 130 Mpc | about 70 |
| 11 | 0.25 cMpc | 4.1×10¹⁰ | 32 Mpc | about 70 |
| 13 | 62 ckpc | 6.5×10⁸ | 8 Mpc | about 70 |

That is about 700 tiles. Keeping ψ₁ for all would take 1.1 GB, too much, so keep halo lists for all (about 150 MB) and ψ₁ only for the 40 tiles being drawn as gas (65 MB). Galaxies live as records: some 10⁴ within 100 Mpc, of which a few hundred cover more than 5 pixels and one to three are marched. At 141 Mpc a frame no tile can be made in time: fast stretches must use level 7 and baked lists.

**Cost of one covered pixel now (reference march of a galaxy).** 110 steps × 4 rays. Each step: 3 bend noises, 2 warp noises, up to 7 octaves each of two fractals, 26 clump tests: about 19 noise calls, so 8000 a pixel. Biggest item: the fractals. Cuts to try, none made yet: a 128³ map of the two fractals per galaxy kind (19 calls become 4 reads), empty-space skipping above the disc (about half the steps), clump tiles. Expected: 110 steps × 4 reads.

## 8. Decisions taken without asking
- No arXiv access: used search excerpts, marked them so, and went on.
- `cloud/galaxy-census` never existed during this job and `cloud/cmb` only appeared near its end: wrote small stand-ins with a clear seam.
- Used SciPy, Numba and Pillow beside NumPy in the reference code, for transforms and loops.
- Web pictures draw galaxies 6 times too large (3 times in fast flight) and say so. At true size they would be under a pixel.
- Quasar's cones, torus angle and gas clumping are chosen, not derived.
- Held-out galaxies: none used. Papers above are deep surveys and simulations; mixed local samples behind PRIOR fits (Tacconi, Popesso, Moster) were not refitted.

## 9. Downloads to ask for
- Access to `arxiv.org` and `ar5iv.labs.arxiv.org`, to turn ABSTRACT into READ.
- Fit tables of sources 1, 3, 8, 14 and 25.
- One small halo catalogue with merger trees (any public 100 Mpc box) to test trees and group sizes.

## 9b. Asked for and not done
- Close view of a compact red source. Pictures outside visible light and near infrared, except the 21 cm view.
- `LOOK.md`'s three settings (reference, default, cheap) shown side by side: only the reference exists, with a step switch for previews. Nothing here has been timed on a graphics card.
- Clock setting 2 (light takes time, clock running) is designed in §4.1 but has no picture or test.
- Group sizes, quasar counts and bar shares against measurements.

## 10. What still gives it away, and what to try next
See the end of `README.md` on the images branch for the pass-by-pass list. Largest: halo bias at low mass (try third-order displacement and a barrier that knows the tide); disc surfaces too even in texture (needs flow, not only noise); thick dust reads as stone at first glance; no close view of a compact red source; the last glow is a placeholder.
