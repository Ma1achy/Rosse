# Microlensing: design and reference (23 Dec 2026)

Builds on section 6 of `black-holes.md` (formulas, counts) and on `lensing.md`. Reference code: `tools/objects/microlensing/`. Pictures: branch `cloud/microlensing-images`.

**Tags.** SEARCH = read only through a web-search extract; check before relying on it. ABS = quoted in `black-holes.md` from an abstract. PRIOR = from memory. MEASURED = computed by the reference code. DERIVED = worked out here. No paper could be opened in this session (arxiv.org and ar5iv were blocked by the network policy), so nothing here is tagged READ.

## Main findings

1. **Which stars are being lensed can be a pure function of seed, camera and time.** No history, no pair tests, the same answer forwards or backwards, and no jump as the camera moves (section 3). This replaces the "hold the list, then re-seed" plan in `black-holes.md` 6.4.
2. **Durations come out right with nothing tuned; rates do not everywhere.** Mean event times are within 17% of OGLE-IV in four fields. Rates are 1.3 to 1.4 times too high at 2.4° and 5.9° from the plane, and 1.8 to 2.2 times too high at 1.6° to 1.8°. The mass in `milky-way.ts` is too concentrated there (section 4).
3. **Very few drawn stars are affected.** Per million bulge stars, about 55 are changed by over 0.4% at any moment and about 2 by over 34% (MEASURED). The engine draws at most 144,000 stars today, so expect about 8 faintly changed and usually none strongly. "A few hundred at once" needs about ten million drawn stars.
4. **Without an event finder nobody will see this.** With 100,000 stars there are about 3 clear events a year, spread over the sky.
5. **About one star event in five needs more than one point lens** (deviation over 1%), and one in eight by over 20% (MEASURED, 85 events, so ±4%).
6. **The far, middle and near views agree.** The far formula misses exact Schwarzschild light by 2.2/r, with r in GM/c². That is 0.02% at 10⁴ (150,000 km for 10 M☉).
7. **Three things must exist first:** star velocities, one clock in days, and a check that a drawn point is one star, not a tracer for many. None is in the engine now.

## 1. What it looks like

- **From any ordinary distance: one star brightens and fades.** Smooth, symmetrical, once. No ring, no arc, no distortion. The ring is about a milli-arcsecond; a pixel is 220″ at 60° and 1080 lines.
- **The light centre moves too,** by up to 0.354 ring radii, and for longer than the brightening. Still far below a pixel.
- **Colour hardly changes.** Lensing is the same at all wavelengths. When the lens crosses the star's face, limb darkening shifts colours by 1 to 2% (`01-single-event.png`).
- **Two lenses** give sharp jumps where the star crosses a caustic: two images appear or vanish together. A planet adds a bump of hours to a day.
- **Quasars behind a galaxy** flicker for ever by up to 1 to 2 magnitudes over years. Blue light flickers more than red, because the hot part of the disc is smaller.
- **Near a bare black hole** the ring opens to degrees and stars slide round it (`08-bare-hole.png`).

**What simulations usually get wrong** (DERIVED unless noted): a ring drawn round a distant event; brightness applied per unit area; a peak cut at a fixed number instead of by the star's size; event rates set by hand; a pair of stars treated as one lens at its centre of mass whatever its width. The first version here made that last mistake: some listed events never happened. A test now guards it.

**Other renderers.** One search for microlensing in SpaceEngine, Celestia and Gaia Sky found nothing; that is weak evidence. MOLET reports more than 75,000 stored maps to make quasar light curves in real time (SEARCH, 2106.04344). Research codes for two lenses use contour integration (VBBinaryLensing, 1805.05653). The fastest map code combines polygon mapping and a multipole method on a GPU (SEARCH, 2506.02114); `lensing.md` gives 0.8 s for 2000² on an A100. None is a star-field renderer.

## 2. The lens and the star

### 2.1 One lens (`single.py`)
Position, images and light: `black-holes.md` 6.1. Added here:

| Need | Form | Error |
|---|---|---|
| A − 1 at large distance | 4/(s(u²+2+s)), s = u√(u²+4) | exact, no cancellation |
| **Light averaged over a frame** | ((u₀²+2)F − b²E + b² tanφ Δ)/b, b² = u₀²+4, tanφ = τ/u₀, k² = 4/b² | exact; matches quadrature to 10⁻⁸ |
| Star with a size and limb darkening | 64-entry table B₀(z) − Γ B₁(z), z = u/ρ, knots crowded at z = 1 | 0.6% for ρ ≤ 0.1; 1.0% at 0.2; 3.1% at 0.5 |
| The same for ρ > 0.2 | polar integral, 32 or more angles | exact to quadrature |
| Tiny lens, diffraction | peak capped at πw/(1 − e^−πw) | the cap is exact; the shape near it is off by up to 0.7 at w = 1 and 2 at w = 3 |

- **The frame average is what makes fast time work.** At decades per second a whole event fits in one frame. The mean still carries the right light, and frames of any length add up to the same total.
- Softening u by the source size, a common shortcut, is wrong by up to 33%. Do not use it.
- Diffraction never shows for real stars: a Sun-size star in the bulge already removes the effect below about 10⁻⁸ M☉, where diffraction would only start at 10⁻¹¹ (`11-small-lenses.png`). Keep the cap; do not draw fringes.

### 2.2 Several lenses (`multi.py`)
- The lens equation for n bodies becomes one polynomial of degree n²+1. All roots are found together by Aberth's method, starting from the last frame's roots, then checked on the true equation. Two bodies give 3 or 5 images, three give 4 to 10.
- **Star size:** 13 point solves (centre, ring, half-ring) far from a caustic. Near one, flood the images: visit image-plane cells whose ray lands on the star. Starting cells are the images of the star's centre plus every critical point whose caustic point is on the star, so no image can be missed. The change-over is blended.
- Why flooding and not the usual contour method: limb darkening and all bands come at no extra cost, and there are no curves to link. It costs more cells.
- MEASURED error with 24 cells across the star's radius: up to 0.03% for a uniform disc and 0.04 to 0.08% for full limb darkening. It agrees with blind ray shooting to 0.2%.
- In 54 complex events sampled at 6,534 moments, flooding was needed 13 times, at about 30,000 cells each. Those stars were Sun-size; giants will need it more often.
- **Orbits:** closed form in time, apart from Kepler's equation. Lens orbit, binary sources (add each star's own light) and variable sources (multiply the star's light at that moment) need no new machinery: `single.sources`.
- **Blending is free.** Only the lensed star's light is multiplied, and the raster adds its neighbours as usual. Observers call the result blending.
- The delay between images is about 4GM/c³, or 20 microseconds per solar mass. Ignore it.

### 2.3 What a lens is made of (`galaxy.py`, `systems.py`)
Everything comes from the model's stellar mass, the Kroupa mass function and age. Lenses are the unresolved stars already paid for in the galaxy's mass and light, so none adds mass or light.

| Lens | Rule | Share of events (MEASURED, b = −2.4°) |
|---|---|---|
| Free or very wide planets | 21 per star, 0.33–6660 M⊕, slope −0.96 (count and total mass SEARCH; slope PRIOR, and it reproduces both totals) | 5.0% |
| Brown dwarfs | Kroupa below 0.08 M☉ | 15% |
| Stars | living part of the mass function; pairs by mass | 70% |
| White dwarfs | from 0.8–8 M☉ stars (PRIOR) | 8.3% |
| Neutron stars | 1.35 M☉, kick 190 km/s per axis (PRIOR) | 1.4% |
| Black holes | from stars over 25 M☉, 5–16 M☉, kick 50 km/s (PRIOR) | 0.5%, and 18% of events over 120 days |
| Primordial holes, **HYPOTHETICAL** | share × dark halo; **default 0** | 0 |

- Published models give about 1% black holes overall and 40% of the long ones (ABS). This model gives half that. The cut between neutron star and black hole is the likely cause.
- White dwarfs are said to cause about 10% (SEARCH).
- Companions: log-normal separations from `star-planet-formation.md`. Bound planets: dN/dlog q dlog s = 0.61 (q/1.7×10⁻⁴)^p s^0.49, with p −0.93 above the break and 0.6 below (PRIOR).
- **A pair wider than twice its ring is two lenses,** each on its own orbit. Each also feels the other's steady pull, which moves the point of best alignment by (mass ratio)/(separation) in ring units. With that included, one point lens is good to the companion's shear.

## 3. Finding the events (`finder.py`)

### 3.1 The crowd nobody draws
Lenses too faint to draw are nearly all of them, about 10¹⁰ on the way to the bulge. Creating them is impossible, and testing pairs is hopeless.

**The idea.** Stand on one source star. Lenses drift across the bundle of lines running from it to every possible observer. For one square patch of observers, those tracks form a steady random stream, and a steady stream can be drawn from hashes.

1. **Patch.** Divide the observer's side into squares, each 120 ring radii wide (for the heaviest lens of the mass class) and turning with the disc. For a solar-mass lens and a star at 8 kpc that is about 1,900 AU.
2. **Draw.** The key is (seed, cell of stars, mass class, observer cell, time slot). A Poisson count gives the number of tracks. Hashes then give each one its star, moment, depth, mass, velocity and offset.
3. **Thin.** Keep a track with probability (true density × speed)/(upper bound). The bound is tabulated once per star cell; 0.2% of lenses are lost to it.
4. **Evaluate.** With camera, star and lens positions in double precision, u is plain geometry. So Earth's orbit, a flight, or two cameras at once all give the right parallax.

**No jumps at patch edges.** In a border of ±2% of the patch, both neighbours are used, with lens masses multiplied by s² and (1−s)². The event rate goes as root mass, so it is exactly unchanged, and every curve is still that of a real lens. About 15% of tracks sit in some border and carry a reduced mass. Total optical depth is therefore a few percent low.

| Property | Test | Result |
|---|---|---|
| Forwards = backwards | same instants in reverse order | identical bits |
| Search window does not matter | one instant against a 1000-day search | same lenses, u to 10⁻⁹ |
| No pop in flight | 60 AU across many borders, in a field made 3000 times too dense | every one of the 12 largest changes shrinks away as the step is halved |
| Rate, depth, spread of u₀ | 30 years, 200,000 stars, against direct integration | agree within sampling noise |

**Work** (MEASURED per star): 6.8 draws for one instant, 7.6 for a 10-year window; 0.6 survive thinning, and about 0.001 come within u = 4.5 in that window.

**Honest limits**
- Each star has its own private crowd. Two neighbouring stars never share an unseen lens. The chance that they should is about one in a million.
- Tracks are straight. Over decades that is accurate; over millions of years it is not, and the clock should not claim otherwise.
- Kicked neutron stars keep the disc's thickness here. They should be spread wider, so their share near the plane is too high.
- Tracks slower than 60 km/s at the edge of a patch can be missed.

### 3.2 Lenses that are real objects
Named holes, remnants in resolved cells, and any star near the camera are explicit. Each lens's strip across the sky is walked through a hash of star directions (`pairs`). It finds exactly the pairs that testing everything finds.

Ownership passes by distance. The crowd's lens masses fade out inside radius R of the camera, where stars are drawn one by one, and explicit ones fade in, with shares that sum to one (`near_share`, used by both `Field(explicit=R)` and `pairs(near=R)`). In the border one real lens is replaced by two lighter ones, as at patch edges.

When the user picks an event, its hidden lens becomes a real object with its own id, and its light is taken from the unresolved stars of its cell.

### 3.3 Camera speed
The crowd is right at any speed, but fast flight makes each event shorter than a frame. Rule: if the camera crosses more than half a ring per frame, use the frame average; above about 20 rings per frame, switch the crowd off. The error is then the optical depth, 10⁻⁶.

## 4. Against surveys

Nothing was fitted. OGLE-IV values are from table 7 of Mróz et al. 2019 (SEARCH, 1906.02210).

| Field | b | τ (10⁻⁶) measured / model | Events per 10⁶ stars per year | Mean t_E (days) |
|---|---|---|---|---|
| BLG501 | −1.6° | 2.13 ± 0.15 / 3.60 | 24.1 ± 1.4 / 42.5 | 20.5 ± 1.1 / 19.7 |
| BLG504 | −1.8° | 1.45 ± 0.12 / 3.17 | 16.9 ± 1.2 / 37.2 | 20.0 ± 1.2 / 19.8 |
| BLG505 | −2.4° | 2.09 ± 0.17 / 2.46 | 22.2 ± 1.1 / 28.5 | 21.8 ± 1.5 / 20.1 |
| BLG525 | −5.9° | 0.40 ± 0.08 / 0.48 | 3.2 ± 0.5 / 4.5 | 29.9 ± 3.4 / 24.7 |

| Cloud | τ (10⁻⁷) | Rate (10⁻⁷ per star per year) |
|---|---|---|
| LMC | 0.121 ± 0.037 / 0.23 | 0.74 ± 0.25 / 1.24 |
| SMC | 0.32 ± 0.18 / 0.44 | 1.18 ± 0.57 / 1.34 |

- **Why the inner fields are too high.** The model's disc keeps rising exponentially to the centre and the bar is added on top. To 8 kpc at b = −2.4° the thin disc alone gives τ = 0.98 and the bulge 0.94. Counting disc mass twice inside the bar, and a bar with a sharp central peak, are both plausible. This is a fault in the mass model, so the fix belongs there. **Do not scale the event rate.** Microlensing is a useful independent test of that model.
- The LMC is 2.9 standard errors high in τ. Its shape here is PRIOR; the Milky Way in front supplies about half.
- The model's durations fall as t⁻³ at the long end, as measured (SEARCH) and as theory expects. The +3 slope at the short end is hidden by the free planets.
- The surveys count sources brighter than I = 21. Here sources are weighted for a typical main-sequence mix. A red-clump sample would give a rate about 30% higher.
- A full dark halo of 0.4 M☉ holes would give over 8 times the known-star optical depth toward either Cloud, which surveys exclude. So the default share is 0, and the control must say **hypothetical**.

**Published events**

| Event | Input | Result |
|---|---|---|
| OGLE-2011-BLG-0462 (black hole) | 7.15 M☉, 1.52 kpc, source 5.9 kpc (ABS) | ring within the measured 5.50 ± 0.31 mas |
| OGLE-2005-BLG-390 (5.5 M⊕ planet) | q 7.6×10⁻⁵, d 1.610, u₀ 0.359, t_E 11.03 d (SEARCH); path angle 2.756 rad (PRIOR) | bump on 10 August, 16% high; peak 2.92 against a quoted 3.0 |

## 5. Many lenses in one sheet (`maps.py`)

**Quasars and supernovae.** Behind a lens galaxy every line of sight passes many stars, so single events blur into a fixed pattern of caustics that the source crosses. The pattern is a stored map.

- Method: bend at the corners of image-plane cells; far stars interpolated, near stars summed exactly. The mean of the map is the smooth lens to 1% (4.69 to 4.75 against 4.73).
- MEASURED: 512² pixels, 4,108 stars, 2.9×10⁷ rays, 8.4×10⁸ star terms: 0.17 s on 4 CPU cores. The first version, which summed every star in cells near a star, took over 400 times longer.
- Einstein Cross image A (κ 0.394, γ 0.395, SEARCH; all in stars): ring of 1 M☉ = 7.0 micro-arcsec = 12,200 AU at the quasar. At 600 km/s (PRIOR) it takes 9 years to cross.

| Source half-light radius (rings of 1 M☉) | 0.06 | 0.12 | 0.25 | 0.5 | 1.2 | 2.5 | 5 |
|---|---|---|---|---|---|---|---|
| Rms brightness change | 78% | 72% | 60% | 48% | 33% | 22% | 14% |

- **Colour:** disc size ∝ λ^(4/3), so each band reads its own blurred copy. Store the map as a mip chain and pick the level by size.
- **Broad-line gas and the lens's arcs** are far larger than a ring, so they do not flicker. Never multiply an arc by this map.
- **Supernovae** grow at about 10,000 km/s. Near a caustic the extra factor falls from about 10 to 2 in 150 days; elsewhere it stays constant (`12-supernova.png`).
- Each quasar image has its own map, seed and direction of motion. Their intrinsic flicker is shared, with the delays from `lensing.md`.

**Single stars magnified by clusters.** The smooth cluster gives about 155/θ(″). At 0.3″ that is 517, and loose stars (0.8% of critical density, PRIOR) break it into spikes above 2,700 when averaged over 8 stellar radii (`09-cluster-star.png`). The unaveraged peak is higher, roughly as 1/√radius. Use the same map code on a long thin patch. At most a handful of such stars matter at once.

## 6. One path from far to near (`view.py`)

| What the pixel can see | Draw | Change-over |
|---|---|---|
| Images closer than 0.15 px | one star, light × A, at the light centre | – |
| 0.15 to 0.3 px | both forms, weights summing to one | under 1% of the star's peak in any pixel |
| Images apart, each smaller than a pixel | 2 to 5 stars, each with its own light | – |
| Image longer than about 0.5 px | bent rays; the star is a real disc | same light: 4.295 to 4.297 in all five zooms of `07-zoom.png` |
| Hole within about 10⁴ GM/c² | exact metric rays from the lensing system | light error 0.02%, position 0.7% of the ring |

- **Light is conserved because all forms use the same total.** The star's size must enter the point forms too: without it the light jumped 1.6% at the switch.
- The lens equation has one home. This module needs from `cloud/lensing-system`: a lens record of kind *point mass* with position, velocity and mass, and its bent path for rays. From here it gets: images of a point star (position, light, parity) for any list of point masses in one plane.
- That branch turns a ray at a hole's closest approach with a second-order term. Here the thin lens is first order. In the overlap, use the second-order bend for positions, or images will shift by up to 0.7% of the ring at 10⁴ GM/c².
- Gas and dust between star and lens are unaffected. Each image takes the dust on its own path, which is the same path until the view resolves the ring.

## 7. What we must build

Nothing for microlensing exists in the engine. `physics/lensing/planes.ts` has point images and the ring; `compact.ts` has exact Schwarzschild bending; neither is used by the star pass.

| Piece | In the code now | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Clock in days | `stellarTimeMyr` (`photometric/types.ts:136`) | one f64 time and rate, shared by all | – | 16 B | 0 | all | – | seconds as f64 / with light delay |
| Star velocities | none in `camera-starfield.ts` | velocity from population, place and star hash | star seed | 0 (recomputed) | ~60 ops per star, once per window | all | mass model | table as in `galaxy.py` / from the potential |
| One star or a tracer? | levels scale the light (`camera-starfield.ts`, `levelLumScale`) | flag: lensable only if the point is one star | – | 1 bit | 1 test | far | star physics | luminosity under the physical ceiling / true star ids |
| Crowd finder | – | port of `finder.py`, in the star worker | seed, star cells, camera cell, time window | 96 B per kept track, ~13 kB per 100,000 stars after a cut at u < 4.5; tables 0.4 kB per star cell and class | 7.6 draws × ~250 ops per star per window | far, middle | velocities, clock | single lenses / with companions |
| Explicit pairs | – | port of `pairs` | catalogued lenses | 8 B per star for the hash | 27 or more hash reads per lens step | near | nested frames | named holes only / all resolved cells |
| Active list | – | evaluate, choose form, write records | tracks | 200 B × active | table below | all | finder | point × A / images |
| Star pass join | sections 7.1, 7.2 | lensed tail, weight 0 for originals | active list | 64 B + 4 B each | one upload | all | active list | – |
| Several bodies | – | port of `multi.py` | lens id | 5 roots per lens | one solve ≈ 3 to 4 µs (MEASURED, one CPU core here) | far, middle | – | point solves / flooding |
| Quasar maps | – | bake in a worker, mips | lens galaxy, image, seed | 512² r16float + mips = 0.7 MB per image | bake 8.7×10⁸ terms once; 1 read per band per frame | far | lens galaxies with distant quasars | shared library / one per image |
| Event finder UI | – | list, filters, jump, light curve | tracks | 100 B per event | none per frame | – | all above | next event / search by type |

### 7.1 Joining the star pass
Order inside `writeObsAndLutBuffers` (`src/photometric/renderer.ts`). Line numbers are for this branch.

1. Weights are normalised so that drawn stars sum to their budget (`uploadPopulationWeights`, line 1400, from 1613). **Lensing must come after this.** Before it, one bright event would dim every other star.
2. Cluster members are appended (1615), then resolved field stars (1622), which raises `activeSlots` (1627).
3. **New, before `u32[60] = activeSlots` (1631).** For each active star:
   - write 0 to its own entry in `lodWeightsBuf` (4 bytes);
   - append 1 to 5 copies of its 64-byte record at `activeSlots`, each with its image position and `log_amp` set for light × magnification, and with the star's own weight;
   - raise `activeSlots`.
4. The shader needs **no change**. `tile-cull-count.wgsl` reads the weight at line 156 and splits point from haze at 261 from the record's own light.

Why copies and not just a larger weight: the test at line 261 decides from *unweighted* light whether a star is bright enough to be a point. A faint star that brightens 50 times must be able to cross that threshold. With a larger weight it would stay smeared in the haze; with a new record it appears.

**Take care:**
- `noteLodWeights` keeps a shadow of the weights and re-uploads only the changed span (called at line 1404). Zeroed entries must go into the array it compares, or be written again after every upload.
- Restore the old weight when a star leaves the list. The list is rebuilt from time each frame, so keep last frame's indices only for this.
- Set capacity for 1,024 extra records (64 kB) in `totalSlots` (line 2087).
- Measured Hipparcos stars take a separate path from line 241 and store their flux in `dust_or_neb`. Their copies must scale that number instead of `log_amp`. Not tested.
- Positions are f32 there. Image offsets smaller than the f32 step are lost, which does no harm: they are far below a pixel. Near the hole use the nested frames of `cloud/nested-frames`.

### 7.2 Frame outline
```
worker, when the clock or camera leaves the current window:
  for each star cell, mass class, observer patch, time slot:   draw tracks      (finder.candidates)
  keep tracks with least u < 4.5; store [t_in, t_out]; sort by t_in
CPU, each frame:
  live = tracks with t_in < t1 and t_out > t0
  for each live track:
     u, ring, side  = geometry in f64 at t0 and t1                              (finder.state)
     A per band     = table(u/rho) x point formula, or frame mean if u moves far
     if companion matters: roots -> images; near a caustic: flood
     form = one point | blend | images | hand to bent rays
     append records, zero the original's weight
GPU: unchanged star pass
```
Several lenses on one star at once: add their A − 1. With τ near 10⁻⁶ this happens to about one lensed star in 20,000.

### 7.3 Cost per frame
Operation counts, not timings.

| Drawn stars | Changed by > 0.4% at once | Operations per frame | Upload |
|---|---|---|---|
| 144,000 (largest tier now) | ~8 | ~2,000 + about one two-body solve | ~0.5 kB |
| 1,000,000 | ~55 | ~15,000 + ~10 solves | ~4 kB |
| 10,000,000 | ~550 | ~150,000 + ~100 solves | ~40 kB |

- Per star: ~200 for geometry, ~50 for light in three bands, ~50 to pack. A two-body solve is about 3,000 to 5,000 operations (estimate), warm-started. The solve counts assume one star event in five needs one.
- **No event in view: a time comparison per stored track,** so effectively nothing.
- Window rebuild: 7.6 draws × 250 operations × 144,000 stars = 2.7×10⁸, in a worker, once per 10 simulated years. At 30 years a second that is 8×10⁸ a second. Longer windows cost less per year.
- GPU: 8 to 550 more points among 10⁵ to 10⁷.

### 7.4 Time control and event finder
- **Rate** from 1 minute to 30 years per second, logarithmic, either sign, plus pause and jump to date. Time is one f64 in days, so every state is computed directly from it.
- **Slow events need slow time.** On jumping to an event, set the rate to t_E/5 per second, so rise and fall take about 10 seconds.
- **Finder list:** star, date of peak, t_E, peak brightness, lens type and mass, companion or planets. Filters: type, brightness, duration, "has a planet", "black hole", "in this view". It searches the next window and doubles it until something is found.
- **View:** the star field with the star marked; its light curve with a moving marker; and a *magnified inset* tracing the images at 100 pixels per ring, labelled with its scale (typically about a million times the main view).
- Jumping sets time and target; it never creates an event. If nothing passes the filter, say so.
- An "exaggerate" control, if wanted, may enlarge the *inset* only. Never the rate or the sky.

### 7.5 Build order
1. Clock in days and star velocities. Other objects need both.
2. Crowd finder in the star worker, single lenses, tested against this reference by seed: `pcg4d` is bit-identical.
3. Lensed tail in the star pass, point form only. First visible result.
4. Event finder with light curve and inset.
5. Companions and planets; image splitting.
6. Explicit pairs for named holes; hand-over to the lensing system's rays.
7. Quasar maps, then supernovae and cluster stars.
8. Primordial holes as a labelled option.

## 8. Which parts are exact

| File | Exact | Approximate |
|---|---|---|
| `single.py` | formulas, frame average, disc light, wave formula | 64-entry table, softened runtime form |
| `multi.py` | images, critical curves, orbits | star size: grid and 13-point sum |
| `finder.py` | geometry, statistics, repeatability | straight tracks, private crowds, border masses, 0.2% loss |
| `galaxy.py` | integrals, to sampling noise | the Milky Way itself: speeds, kicks, remnant masses (PRIOR) |
| `systems.py` | – | all laws; planets drawn round single stars only |
| `view.py` | Schwarzschild sweep, total light | thin lens near a hole |
| `maps.py` | near stars | far-star interpolation (0.4% rms), finite star field |

Run the tests with `runtests.sh` (30 tests, several processes). Needs numpy, scipy, numba and mpmath; pictures also need matplotlib and Pillow. Pictures: `python3 pictures.py <name>`; the numbers above: `python3 measure.py <part>`.

## 9. Weak points

1. The inner-bulge rate is up to 2.2 times too high until the mass model is repaired.
2. Published numbers were read through search extracts only.
3. Kicks, remnant masses, stellar speeds and Cloud shapes are from memory.
4. The engine join is a design read from the code. It has not been run.
5. Black-hole events come out at half the published share.
6. Turning a picked event's hidden lens into a drawn object, and debiting its light, is designed but not built.

**Downloads to ask for:** OGLE-IV bulge tables 5 to 7 (event list and efficiencies), to compare full histograms and not only means; OGLE LMC and SMC event tables; the MOA-II planet table.

## 10. Sources
SEARCH, by search extract: Mróz 2019 1906.02210 · Mróz 2020 2004.07289 · Mróz 2024 2403.02398 · OGLE SMC 2025 2507.13794 · Sumi 2023 2303.08280 · Lam 2020 1912.04510 · Gaia astrometric predictions 2609.10705 (white-dwarf share) · Beaulieu 2006 astro-ph/0601563, with 0902.1761 and 2611.05535 for its parameters · Skowron & Gould 2012 1203.1034 · Bozza 2018 1805.05653 and 2025 2410.13660 · Weisenbach 2025 2506.02114 · MOLET 2106.04344 · Einstein Cross κ and γ 2611.12448 · cluster microlens ring 2411.13816.
ABS or PRIOR through `black-holes.md` and `lensing.md`: Sahu 2025, Sugiyama 2019, Kelly 2018. PRIOR: Suzuki 2016 (planet law), Gould 2008 (13-point sum), Kroupa 2001.
