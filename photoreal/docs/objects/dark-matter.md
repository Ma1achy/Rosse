# Dark matter: where it is, and an accurate view of it (22 Dec 2026)

**Tags.** READ = seen in the source text. ABS = seen only in the abstract. 2ND = quoted by another paper. CODE = in our repository. CALC = my own arithmetic for this report. EST = estimate, not measured. MEM = from memory, unchecked. arXiv numbers link to the table in §6. No GPU timing was run.

## 1. The rules

### One galaxy
| Quantity | Rule | Scatter, notes | Tag |
|---|---|---|---|
| Halo mass from stars | m\*/M = 2·0.0351 / [(M/M₁)^−1.376 + (M/M₁)^0.608], M₁ = 10^11.59 | 0.15 dex in m\* at fixed M | READ 1205.5807 |
| Effect of type | Passive centrals have haloes ≥2× heavier at equal m\* (10^10.3–11.6) | >3σ above 10^10.7 | ABS 1509.06762 |
| Concentration | log c₂₀₀ = 0.905 − 0.101 log(M₂₀₀ / 10¹² h⁻¹M☉) | 0.11 dex | READ 1402.7073 |
| Profile, dark-matter-only | Einasto, α = 0.155 + 0.0095ν² (2ND, Gao+ in 1401.1216). NFW is close for 0.01–1 R₂₀₀ | α scatter ~0.2 dex | READ 1401.1216, 1402.7073 |
| Contraction | M_DM(<r) = 1.023 · M_DM,DMO · (M_tot,DMO / M_tot)^−0.54, solved by iteration | calibrated only near 10¹² M☉ | READ 1911.04557 eq. 10 |
| Cores | Strongest at m\*/M ≈ 5×10⁻³ (m\* ~ 10⁹), r_c ≈ 1–5 kpc. None ≳100 pc below m\* ~ 10⁶. Milky Way mass contracts instead | FIRE-2; depends on feedback model | ABS 2004.10817 |
| Shape with gas and stars | b/a = 0.94, 0.92, 0.91, 0.89, 0.89 and c/a = 0.71, 0.71, 0.72, 0.73, 0.74 at R₂₀₀/16, /8, /4, /2, 1 | ±0.09; means of the paper's 30-halo table | CALC from READ 1910.04045 |
| Shape without them | b/a = 0.59→0.74, c/a = 0.47→0.61 over the same radii | ±0.10–0.14 | same |
| Second simulation | Illustris at 0.15 R₂₀₀: b/a 0.87, c/a 0.70 (dark-only 0.68, 0.52) | mass slope ≈ −0.025 | READ 1809.07255 |
| Orientation | Short axis to disc axis: 19 ± 20° | 6 of 30 haloes twist strongly | READ 1910.04045 |
| Spin | λ′ lognormal, median 0.035, σ = 0.5. Millennium medians 0.037–0.043 | mostly along the short axis | READ astro-ph/0011001, ABS astro-ph/0608607 |
| Edge | Two density drops: ~0.6 and ~1.4 R₂₀₀m (splashback). Steepening factor [1+(r/r_t)⁴]⁻², r_t = (1.9 − 0.18ν)R₂₀₀m, or (0.62 + 1.18e^(−Γ/1.5))R₂₀₀m for accretion rate Γ | ill-defined between paired haloes | radii ABS 2002.09497; formulas READ 1401.1216 |

A shape that is nearly constant with radius is a gift: one affine map per component is enough.

### Subhaloes, streams, fine texture
| Quantity | Rule | Tag |
|---|---|---|
| Counts | N(>m) = 913·[(m/M₅₀)/10⁻⁵]^−0.9 inside r₅₀, from dN/dm ∝ m^−1.9 (fits range −1.87 to −1.93). High-mass cut exp[−(μ/0.096)^1.29] | CALC from READ 0809.0898; READ 0911.4484 |
| Scatter | Wider than Poisson. Fewer subhaloes in concentrated, early-formed haloes, but that explains little of the scatter | READ 0911.4484, 1006.2882 |
| Position, dark-only | Number density Einasto, α = 0.678, r₋₂ = 0.81 R₂₀₀, the same at all masses | READ 0809.0898 |
| Loss to the disc | Kept fraction ≈ 0.7 within 300 kpc, ½ within 100, ⅓ within 50, ~0 within 20. FIRE: none above 3×10⁶ M☉ within 15 kpc | READ 1811.12413, ABS 1701.03792 |
| Concentration | c = 19.9·[1 + Σ(aᵢL)ⁱ]·[1 − 0.54 log(r/R₂₀₀)], L = log(m/10⁸h⁻¹M☉), a = −0.195, 0.089, 0.089 | READ 1603.04057 |
| Tidal trimming | ρ_NFW · e^(−r/r_cut) / (1+r_s/r_cut)^0.3 | READ 2011.07077 |
| Mass share | Resolved share inside r₅₀ in halo Aq-A rises with resolution: 8.6, 9.7, 11.3, 12.2, 13.2%. **Not converged.** Extrapolated to Earth mass: well below 3% inside 100 kpc, below 0.1% inside the Sun's orbit | READ 0809.0898 |
| Fine streams | ~10¹⁴ overlap at 8 kpc; the largest holds ~0.1%. Inner caustics lie below the mean density | ABS 1002.3162 |

**So:** do not draw caustic sheets or "fibres" inside a galaxy. Real visible structure is the edge, big recent mergers, satellites with their trails, and the wake of a heavy companion. Shells need a recent near-radial merger (ABS 1111.2864).

### Milky Way
- **Mass: sources disagree.** Cautun+2020: M₂₀₀ total 1.08 (+0.20/−0.14)×10¹² M☉, of which dark 0.97, with c = 9.4 before contraction (READ). Gaia DR3 rotation-curve fits to the *same* curve give 1.8 or 6.9×10¹¹ depending on profile. Streams, clusters and satellites favour 0.7–1.6×10¹². The 2026 review calls the Keplerian reading "plausible but systematically challenged" (fits 2ND, Ou+2024; verdict READ, 2608.10189). **Use 1.0×10¹² and show the range 0.5–1.6.**
- **Local density:** 0.4–0.6 GeV/cm³ from local studies, 0.3–0.5 from global ones (ABS 2012.11477). 1 M☉/pc³ = 37.5 GeV/cm³.
- **Shape:** matter flattening 0.75 ± 0.03 from streams (ABS 2311.17202). The stellar halo is 10:8:7, tilted 25° (ABS 2208.04327). A 2023 review says the 3D shape is still largely unknown (READ 2304.09136).
- **LMC:** 1–2×10¹¹ M☉ (READ 2304.09136). Its wake changes dark density by roughly ±20% (the contours drawn) in a trail plus a broad northern excess (READ 1902.05089). The observed stellar trail is 1.4 ± 0.2 times denser than the model (READ 2104.09515).

### Groups, clusters, web
- Mergers: collisionless haloes pass through and gas lags. In the Bullet cluster, total mass is offset from the plasma at 8σ, with galaxy groups 0.72 Mpc apart (READ astro-ph/0608407). Over many collisions, dark mass sits within 5.8 ± 8.2 kpc of the stars (ABS 1503.07675; a re-analysis found errors in its offsets and relaxes its limit from 0.47 to ≲2 cm²/g, ABS 1701.05877).
- Bridges: an excess of 1.6 ± 0.3×10¹³ M☉ in a 7.1 × 2.5 h⁻¹Mpc box between massive galaxy pairs (ABS 1702.08485), so ~0.4 M☉/pc² on average (CALC). A222/223 has a direct 4.1σ bridge (READ 1207.0809).
- Web shares, mass / volume: nodes 11/<0.1%, filaments 50/6%, walls 24/18%, voids 15/77%; void density 0.2 of the mean. Other methods differ widely, e.g. voids 13–93% of volume (READ 1401.7866).
- Filament profile (TNG300): 1+δ = A / [1+(R/r₀)^α]. Short (<9 Mpc): A = 82, r₀ = 0.25 Mpc, α = 1.41. Long (≥20 Mpc): A = 43, r₀ = 0.24, α = 1.45 (READ 2109.06198; the caption of its Table 2 says "short", the text says long). This averages over haloes on the spine, so the diffuse part is fainter.
- Halo bias b(ν) = 1 − Aν^a/(ν^a+δ_c^a) + Bν^b + Cν^c (form READ 1001.3162; take coefficients from its Table 2). Low-mass haloes spin along their filament, high-mass across it, flipping near 5×10¹¹ h⁻¹M☉ (ABS 1805.00033).
- Clustering at −20<M_r<−19: r₀ = 3.62 h⁻¹Mpc, slope 1.66 (blue); 6.63, 1.94 (red) (READ 1005.2413).

### What full physics and other dark matter change
| Case | Change to the picture | Tag |
|---|---|---|
| Gas and stars added | Rounder, contracted, few inner clumps; matter power down by up to 20% to k ~ 10 h/Mpc | above; ABS 1707.03397 |
| Resolution artefacts | Most subhalo disruption in simulations is numerical. Below the cut-off, warm-matter filaments break into false evenly spaced beads | ABS 1711.05276, astro-ph/0702575 |
| Warm | Counts × (1 + 2.7 M_hm/m)^−0.99; still cuspy | READ 1308.1399; it prints the exponent as β = 0.99, the minus sign is mine |
| Fuzzy | Core r_c = 1.6 m₂₂⁻¹(M/10⁹)^−1/3 kpc, halo full of core-sized granules | READ 1407.7762 |
| Self-interacting (1 cm²/g) | Constant-density cores; subhalo counts only slightly lower | ABS 1208.3025 |

These can be parameters later. Cold dark matter is the default.

## 2. The shapes, and what the view should show

**What published pictures show.** Millennium: projected density in a 15 h⁻¹Mpc slab, coloured by density and velocity dispersion (READ astro-ph/0504097). Aquarius: brightness = log of projected *squared* density, hue = ρ²-weighted velocity dispersion, designed so that greyscale keeps only density (READ). Most N-body images are kernel-smoothed particles, which blurs sheets and caustics; the phase-space-mesh method keeps them (READ 1111.3944, 1208.3206).

**Why ρ² misleads.** Contrast of a 10⁸ M☉ subhalo 150 kpc from the centre, averaged over a 0.5 kpc pixel: about 15× the host in column, about 2×10⁵× in ρ² (CALC). The squared image is a picture of clumps, and of gamma rays if dark matter annihilates. It is not a picture of mass.

**Recommended view**

| Setting | Outside one galaxy | Inside, looking round | Deep universe |
|---|---|---|---|
| Quantity | Column Σ | Column from camera to 1.5 R₂₀₀m | Column through a stated slab (default 20 Mpc) |
| Fixed log range | 0.3–3000 M☉/pc² | 10–3000 M☉/pc² | 0.03–300 M☉/pc² |
| Typical values (CALC) | 780 at 2 kpc, 173 at 10, 45 at 30, 7 at 100, 1.7 at 200 | uncontracted NFW from the Sun: 620 at 5° from centre, 98 at 90°, 63 opposite; LMC adds ~180 at 2° | mean 0.04 per Mpc; filament core ~3; halo centres >1000 |
| Look | Smooth flattened glow, dots outside ~50 kpc, soft edge | Broad 10:1 gradient, LMC the one obvious patch | Haloes as bright knots on faint threads |

- **Colour:** one map whose lightness rises steadily (inferno, magma or cividis type), never rainbow (READ matplotlib guide, Crameri+2020). Use a violet-to-white map so that it is never mistaken for starlight.
- **Fixed range, not auto.** Auto range makes the halo change brightness as the camera moves, and hides real differences between galaxies. Keep auto as an option.
- **Optional hue = velocity dispersion** at constant lightness, off by default. It separates hot host from cold subhaloes honestly.
- **Optional "structure" mode:** Σ divided by the smooth halo, ±, for the wake and streams. They are only ~5–20% effects, invisible in log Σ. Label it as contrast.
- **No smoothing beyond the pixel.** Sub-pixel subhaloes join the smooth term, never a blurred sprite.
- **Marking.** Always on screen: "Dark matter: inferred from gravity, not seen. Model." Panel text: known from data (rotation curve, total mass range), statistical (subhalo positions are one random draw), assumed (cold dark matter). Draw the visible galaxy as a dim overlay. For the Milky Way show the mass range.
- **Units:** M☉/pc² for columns, M☉/pc³ and GeV/cm³ for slices, plus a kpc or Mpc bar and an R₂₀₀ ring.
- **Hypothetical gamma-ray map:** annihilation J = ∫ρ² dl (GeV² cm⁻⁵), or decay D = ∫ρ dl (GeV cm⁻²), which is the Σ map rescaled. Banner: "Hypothetical. No confirmed signal." With clumps down to Earth mass, the extrapolated boost is 232× for a distant observer but only 1.9× from the Sun (READ 0809.0894), so it depends on the camera. Fourteen years of Fermi dwarf-galaxy data show no significant combined signal, and limits reach below the standard thermal rate for masses ≲100 GeV (ABS/READ 2311.04982). The Galactic Centre excess remains debated.

## 3. Recommended model

### 3.1 One density function for haloes, subhaloes and clusters
**What is wrong in the code now (CALC on `halo.ts`).**
- *Too light outside.* The Hernquist match to a 10¹² M☉ NFW holds 71% of its mass at 200 kpc, at 40% of its density.
- *Flattening on the wrong quantity.* `haloQ` = 0.7 is a *matter* shape (Chua+2019) but is applied to the *potential*. With a 40 kpc scale that implies a matter axis ratio of 0.45 at 8 kpc and 0.42 at 20, and negative density on the axis beyond 27 kpc.
- *No contraction.* A Milky Way halo then gives 0.27 GeV/cm³ at the Sun, against 0.35 with it.
- *Old view* (`arch/volumetric-emission`, `observable.wgsl`): the spherical Hernquist, marched in up to 4096 steps, viridis, automatic 5-decade range.

**Density:** ρ = ρ_s τ² / [x(1+x)²(x²+τ²)], x = r/r_s, τ = r_t/r_s. This is the truncated NFW of Baltz+2009 (READ 0705.0682: falls as r⁻⁵, finite mass).

**Column from 0 to s along a ray** (CALC). With b = closest approach, all in units of r_s, r = √(b²+s²), w = √(b²+τ²):

F = τ²·[ −P·J + Q·(J − I₂) − D·τ²·K₁ + E·K₀ ]
- J = 2/√(b²−1) · atan[√((b−1)/(b+1))·s/(r+b)] for b>1; J = ln{[√(1+b)(r+b)+√(1−b)s]² / [2b(r+b)(1+r)]}/√(1−b²) for b<1
- I₂ = [s/(1+r) − J]/(b²−1), K₀ = atan(s/w)/w, K₁ = ln{(rw+τs)/(b√(b²+s²+τ²))}/(τw)
- A = 1/τ², Q = −1/(1+τ²), P = −(3+τ²)/(1+τ²)², D = −(A+P), E = [1/(4(1+τ²)) − A − P/2 − Q/4](1+τ²) − D

F is odd in s, so any segment is F(s₂) − F(s₁), including from a camera inside. For |b−1|<0.05, blend the values at b = 0.95 and 1.05. **Tested in 32-bit** on 6000 random rays each for full chords and inside cameras: no failures, median error 10⁻⁶ or less, 99% below 0.6%, worst 3%. (The textbook atanh form does fail in 32-bit; use the logs above.)

Ellipsoids use the affine map in `LIT-D-reformulations.md` §1.3. Cored dwarfs, self-interacting and fuzzy cores, and ρ² for gamma rays do not fit this form; they need that note's (b, s) table instead.

### 3.2 Smooth halo
1. M₂₀₀ from stellar mass (existing lane 0), c (lane 1), λ (lane 2). Shapes (b/a, c/a), tilt, formation time Γ and subhalo seed need new lanes, from 4 up.
2. Contract with the galaxy's own disc, bulge and gas (§1). For m\*/M near 5×10⁻³ apply the core profile instead.
3. Multiply by the edge factor, subtract the mean profile of the subhaloes to be drawn, and fit **two** truncated-NFW components on the CPU once per galaxy.
   - Milky Way test (CALC, before subhalo subtraction): scale radii 5.1 and 41.6 kpc, shared r_t = 475 kpc. RMS density error 2.8%, worst 10.5%, over 0.7–430 kpc.
   - Circular speed from the contracted target: 226 km/s at 8.2 kpc, 209 at 20, 188 at 50.
4. Inner component: b/a 0.94, c/a 0.71, short axis on the disc axis. Outer: 0.89, 0.74, tilted by a draw of 19 ± 20°.
5. **Use the same two components for the rotation curve**, so view and gravity cannot disagree. Potential flattening must be derived from this density, not set to 0.7.
6. LMC-type wake: moving companion halo plus a dipole shift of the outer component and a trail (3.4). Amplitude ~20%.

**Cost:** two closed-form evaluations per pixel, no steps, no texture (cored haloes: two table reads each). EST ~150–200 arithmetic operations per pixel, well under 0.1 ms at 1080p on a laptop GPU. Dark matter neither absorbs nor is absorbed, so the view skips the dust march and noise entirely.

### 3.3 Subhaloes in the one octree
- Draw masses from N(>m), positions from the radial law × disc survival, c and r_t as above, with r_t = R[m/3M(<R)]^⅓ (MEM, standard). Named satellites claim the largest ones first, so every visible dwarf sits in its own subhalo.
- Generate per octree node by mass band, deterministic from node and seed. **Draw when contrast over the pixel exceeds ~5%;** otherwise the node returns its mean mass to the smooth term. Total mass never changes.
- Contrast at R = 150 kpc in a 0.5 kpc pixel: 0.75 (10⁶ M☉), 3.8 (10⁷), 15 (10⁸), 43 (10⁹). At R = 50 kpc: 0.16, 0.9, 3.8, 12 (CALC).
- **Numbers, Milky Way mass, disc loss included (CALC):** ~110 above 10⁸, ~900 above 10⁷, ~7000 above 10⁶ M☉. A whole-galaxy view needs ~10³–10⁴; nothing smaller shows. From the Sun the same set suffices apart from rare nearby ones.
- **Cost:** full-size discs above 10⁶ M☉ average only 0.4 layers over a 500 kpc frame (CALC), so EST about one fifth to one half of the smooth-halo cost, plus node culling.

### 3.4 Streams
Thin tubes along the past orbit of visible satellites, which the star streams already need. Gaussian or 1/(1+R²/a²)² cross-section, width ≈ the satellite's tidal radius, mass = what it has lost. Each straight piece integrates in closed form. Example: 10¹⁰ M☉ over 500 kpc with 5 kpc width gives ~1.6 M☉/pc² against ~30 for the host at 40 kpc, about 5% (CALC). **Draw only in structure mode**, 1–5 streams × ~32 pieces, EST <0.05 ms. External stream photographs in common use are mostly held out; use Sagittarius, GD-1, Pal 5 and M31.

### 3.5 Between galaxies
- **Pairs and groups:** add each galaxy's own halo. On first approach each keeps its shape. In a cluster merger move gas separately and leave dark matter with the galaxies.
- **Web:** nodes = existing galaxy and group haloes; edges = seeded links between neighbours, favouring close, massive pairs. Filament = two cylinders A/(1+R²/a²): 67 at 0.25 Mpc plus 8.8 at 1.54 Mpc, which matches the TNG300 short-filament fit within 6% over 0.02–3 Mpc (CALC). The chord is πa·A/√(1+R²/a²)/sinθ, or an atan for part of a ray. Cut at ~3 Mpc and curve with 4–8 pieces.
- **Walls and voids:** a coarse octree density field at 0.2 (void) to ~1 (wall) of the mean; no visible sheet edges. Rescale so that a large volume averages exactly to Ω_m.
- **Cost:** EST 10²–10³ filaments in a deep view, tile-culled, ~0.1–0.3 ms. Distant haloes below a pixel reduce to one point of known mass.

## 4. Checks
| Check | Target | How |
|---|---|---|
| Mass | Smooth + drawn subhaloes = target monopole within 1%, at every detail level | CPU test, sweep the cut |
| Rotation curve | Milky Way: total ~230 km/s near the Sun, falling mildly to 25 kpc; accept the spread between analyses | Same components as the view |
| Local density | 0.3–0.6 GeV/cm³ at 8.2 kpc | Point sample |
| Axis ratios | c/a 0.71–0.74 ± 0.10, b/a 0.89–0.94 ± 0.09, tilt 19 ± 20° | Shape tensor over 1000 seeds |
| Subhalo counts | Slope −0.9; ratio to dark-only 0.7, ½, ⅓, ~0 at 300, 100, 50, 20 kpc | Count draws |
| Clumpiness | Variance and power spectrum of Σ/Σ_smooth, 5–100 kpc, in an annulus 50–200 kpc | Against projections of Auriga or FIRE-2 *full-physics* haloes made by us |
| Edge | Steepest slope near 1–1.4 R₂₀₀m | Radial slope |
| Lensing shear | ΔΣ(R) = mean Σ(<R) − Σ(R), stacked by m\* and colour | SDSS stacks (1509.06762; bins at z_eff ≥ 0.064, so far beyond the held-out galaxies) |
| Web | Mass and volume shares; r₀ and slope; filament profile | Large seeded box |

**Held-out cautions.** The slope of `spiralHaloMass` comes from Posti+2019, which uses SPARC and so partly held-out galaxies. Re-cut it, or use Moster plus the colour split. The RAR check in `GAPS.md` also rests on SPARC: use the Milky Way, M31 and M33, or a re-cut. ELVES satellite counts must not be used. SAGA (378 satellites in 101 systems at 25–40.75 Mpc, ABS 2404.14498) is a possible replacement, but its distance range alone does not rule out NGC 1300 or NGC 4676, and I did not check its host list.

## 5. Build order
1. **Two-component closed-form halo, column view, fixed scale, label.** Largest gain and practically free. It replaces the 4096-step march and fixes the outer mass; the formula is already tested in 32-bit.
2. **Contraction and corrected flattening**, shared with the rotation curve. This changes orbits and disc heights, so it needs its own before/after check.
3. **Subhaloes in the octree** with mass-conserving fade; named satellites and the LMC first.
4. **Pairs, groups and filaments** for the deep view.
5. Velocity hue, structure mode (streams, wake), hypothetical gamma-ray map.
6. Warm, fuzzy and self-interacting options.

## 6. Sources and downloads to ask for
All arXiv texts were read online on 22 Dec 2026.

- **Halo mass, concentration, lensing:** [1205.5807](https://arxiv.org/abs/1205.5807) (2013), [1402.7073](https://arxiv.org/abs/1402.7073) (2014), [1509.06762](https://arxiv.org/abs/1509.06762) (2016)
- **Profile, core, edge:** [0705.0682](https://arxiv.org/abs/0705.0682) (2009), [2004.10817](https://arxiv.org/abs/2004.10817) (2020), [1401.1216](https://arxiv.org/abs/1401.1216) (2014), [2002.09497](https://arxiv.org/abs/2002.09497) (2020)
- **Shape, spin:** [1910.04045](https://arxiv.org/abs/1910.04045) (2019), [1809.07255](https://arxiv.org/abs/1809.07255) (2019), [astro-ph/0011001](https://arxiv.org/abs/astro-ph/0011001) (2001), [astro-ph/0608607](https://arxiv.org/abs/astro-ph/0608607) (2007)
- **Subhaloes:** [0809.0898](https://arxiv.org/abs/0809.0898) (2008), [0911.4484](https://arxiv.org/abs/0911.4484) (2010), [1006.2882](https://arxiv.org/abs/1006.2882) (2011), [1701.03792](https://arxiv.org/abs/1701.03792) (2017), [1811.12413](https://arxiv.org/abs/1811.12413) (2019), [1603.04057](https://arxiv.org/abs/1603.04057) (2017), [2011.07077](https://arxiv.org/abs/2011.07077) (2021), [1711.05276](https://arxiv.org/abs/1711.05276) (2018)
- **Fine structure, rendering:** [1002.3162](https://arxiv.org/abs/1002.3162) (2011), [1111.2864](https://arxiv.org/abs/1111.2864) (2011), [1111.3944](https://arxiv.org/abs/1111.3944) (2012), [1208.3206](https://arxiv.org/abs/1208.3206) (2012), [astro-ph/0504097](https://arxiv.org/abs/astro-ph/0504097) (2005)
- **Milky Way:** [1911.04557](https://arxiv.org/abs/1911.04557) (2020), [2608.10189](https://arxiv.org/abs/2608.10189) (2026), [2012.11477](https://arxiv.org/abs/2012.11477) (2021), [2311.17202](https://arxiv.org/abs/2311.17202) (2023), [2208.04327](https://arxiv.org/abs/2208.04327) (2022), [2304.09136](https://arxiv.org/abs/2304.09136) (2023), [1902.05089](https://arxiv.org/abs/1902.05089) (2019), [2104.09515](https://arxiv.org/abs/2104.09515) (2021)
- **Clusters, web:** [astro-ph/0608407](https://arxiv.org/abs/astro-ph/0608407) (2006), [1503.07675](https://arxiv.org/abs/1503.07675) (2015), [1701.05877](https://arxiv.org/abs/1701.05877) (2017), [1702.08485](https://arxiv.org/abs/1702.08485) (2017), [1207.0809](https://arxiv.org/abs/1207.0809) (2012), [1401.7866](https://arxiv.org/abs/1401.7866) (2014), [2109.06198](https://arxiv.org/abs/2109.06198) (2022), [1001.3162](https://arxiv.org/abs/1001.3162) (2010), [1005.2413](https://arxiv.org/abs/1005.2413) (2011), [1805.00033](https://arxiv.org/abs/1805.00033) (2018), [1707.03397](https://arxiv.org/abs/1707.03397) (2018)
- **Alternatives, gamma rays:** [1308.1399](https://arxiv.org/abs/1308.1399) (2014), [astro-ph/0702575](https://arxiv.org/abs/astro-ph/0702575) (2007), [1407.7762](https://arxiv.org/abs/1407.7762) (2014), [1208.3025](https://arxiv.org/abs/1208.3025) (2013), [0809.0894](https://arxiv.org/abs/0809.0894) (2008), [2311.04982](https://arxiv.org/abs/2311.04982) (2023)
- **Colour maps:** [matplotlib guide](https://matplotlib.org/stable/users/explain/colors/colormaps.html), [Crameri+2020](https://www.nature.com/articles/s41467-020-19160-7)

Paper years are from memory where the arXiv page did not show them.

**Images and data to compare (nothing was downloaded)**

| Set | Use | Size | Licence as stated |
|---|---|---|---|
| [FIRE-2 public release](http://flathub.flatironinstitute.org/fire) | Full-physics halo projections, clumpiness | 119 simulations; per-file size not checked | "Creative Commons BY 4.0" |
| [Auriga](https://wwwmpa.mpa-garching.mpg.de/auriga/data) | The same, plus shapes | not checked | none found on the pages read |
| [TNG data](https://www.tng-project.org/data/) | Halo cutouts, filaments | TNG50-4-Dark 1.2 GB per snapshot; TNG100-3-Dark 5.7 GB | none found on the page read |
| [TNG media](https://www.tng-project.org/media/) | Dark-matter pictures | web images | "Anyone is welcome to download, distribute, and share"; credit; contact them first for commercial use |
| [Via Lactea](https://www.ucolick.org/~diemand/vl/) | Dark-only halo picture | not checked | CC BY-NC 2.5 |
| [Millennium](https://wwwmpa.mpa-garching.mpg.de/galform/virgo/millennium/), [Aquarius](https://wwwmpa.mpa-garching.mpg.de/aquarius/) | The classic pictures | images; films 11–285 MB | none found; Millennium asks credit to Springel et al. (2005) |
| [Phat ELVIS](https://localgroup.ps.uci.edu/phat-elvis/) | With/without-disc subhalo lists | page gave no content | not seen |

**First request:** one FIRE-2 Milky Way halo at z = 0 (size not stated on the pages read; check before approving) and one TNG50-4-Dark snapshot (1.2 GB).

**Not settled**
- No source value found for: halo clumpiness (power spectrum of Σ), galaxy shear amplitudes in numbers, the exact dynamic range or colour tables of published pictures, or profiles of thin filaments between ordinary galaxies. The first two must be measured from the data sets above.
- The contraction law is unchecked away from 10¹² M☉.
- All GPU costs are estimates.
- Besides this report I wrote one small text-reading script to the session scratch folder. No source data was saved.

## 7. Haloes are uneven: correction of 23 December (read this before building)

The owner asked: "But isn't dark matter not always perfectly distributed! It's like clouds?/dust?" They are right about the outer halo and about everything between galaxies. Sections 2 and 3 lean too far towards one smooth glow. Where this section differs from them, this one holds.

**Share of a halo's mass that is not smooth** (dark matter only, ABS 1010.2491):

| Where | In bound clumps | In all found structure, mostly tidal streams |
|---|---|---|
| Inner 35 kpc | 0.5% | 3.3% |
| Everything inside r50 | 14% | 35% |
| Near r50 (outer halo) | about 30% | about 60% |

- r50 here is the radius inside which the mean density is 50 times critical, some hundreds of kpc for a Milky Way.
- A disc galaxy clears clumps from the inner part: about 2 times fewer inside 100 kpc and over 5 times fewer inside 25 kpc, none above 3e6 suns inside 15 kpc (SEARCH, 1701.03792). So the inside is smoother still, and the outside stays lumpy.
- A heavy companion makes the halo lopsided: its wake is about 30% denser than the undisturbed halo in idealised runs (READ, quoted in 2511.02031), and the outer halo beyond 30 kpc shifts by some 15 to 25 kpc from the disc (SEARCH, 2010.00816). No round or egg-shaped halo can show this.
- About 1e14 streams overlap at 8 kpc, and the densest near the Sun reach about 1% of the local mean (ABS 1002.3162, 1010.2491). So near the Sun it is smooth because there are too many threads to tell apart.
- On large scales the density is roughly lognormal: threads, knots and empty voids (SEARCH).
- Alternative models differ more: fuzzy dark matter fills the halo with interference grains. Keep as an option, off.

**How it differs from dust and cloud.** Dust and cloud gas cools, collides, is stirred and shocked, and so breaks into wisps with sharp edges. Dark matter does not collide or cool. It keeps its speed, so its unevenness is round clumps with dense centres, long soft streams along old orbits, shells after head-on mergers, and lopsided wakes. Do not reuse the dust noise: it would give the wrong kind of texture.

**Model.**
1. Smooth halo in closed form, as section 3, but holding only the share of mass that is left after the rest.
2. Clumps in closed form, from the few largest down to the pixel limit, in the one octree.
3. **Streams and shells, new:** each halo gets a seeded list of past mergers (mass, time, orbit), from the published merger rates. Each lays debris along its orbit, wide and faint when old, narrow and dense when recent. Head-on ones leave shells. They follow orbits in this halo's own potential.
4. **Lopsidedness, new:** shift and stretch of the outer halo and the wake behind a heavy companion.
5. Store 3 and 4 as a coarse density field in the octree, made on the CPU once per halo, and add it with a short march of a few soft steps, no sharper than the field's cells. Closed forms stay for 1 and 2. Compare against a fine march; give error against steps.
6. The total mass stays exact: whatever goes into clumps, streams and wake is taken from the smooth part, radius by radius, to match the table above.

**The view.** Mass on a log scale hides unevenness of 5 to 30%, because the column adds up hundreds of kpc. So the view needs both: the honest mass map as the default, with clumps, companion and lopsided edge visible in it, and a "structure" look (mass divided by the smooth halo) in which streams, shells and wakes stand out, labelled as contrast. Judge the default beside published projected-mass pictures of Milky Way haloes: if ours is a plain glow and theirs is not, ours is wrong.

**Checks.** Share of mass in structure against radius, as the table, over at least 20 seeds; clump counts after disc loss; size of the lopsided part; density histogram on large scales; total mass within 1%.
