# Metrics: every space-time a black hole might have, in one ray tracer (23 Dec 2026)

Labels: READ = full text seen · ABSTRACT · SECONDHAND = search summary only · DERIVED = worked out or measured here, with the code in `tools/objects/metrics/` · PRIOR = from memory. Units G = c = M = 1 unless stated; lengths in r_g = GM/c². Pictures: branch `cloud/metrics-images`.

**A warning about sources.** arXiv and the journals were blocked from this machine, so no paper was read in full. Every line element was written from memory. Where a metric claims to solve field equations, that was **proved numerically** (section 9): Ricci tensor correct to 10⁻¹⁰ for the whole Plebanski–Demianski family, and the matter content right for the others. That is stronger than a citation. The invented test forms (Johannsen, Johannsen–Psaltis, KRZ) solve no equation, so they rest on memory plus the few checks named below, and should be compared with the papers once.

## 1. Answers first

1. **One interface works for everything:** a metric is a record that returns seven smooth numbers at (r, cos θ). One tracer uses them. No metric needs its own renderer.
2. **Kerr, charge, NUT, cosmological constant and acceleration all cost the same.** In Mino time with u = 1/r their radial equation is a cubic force and their direction equation a quadratic one. Adding them to the planned Kerr kernel means nine numbers in a buffer instead of two, plus one cross product for NUT.
3. **Use both forms** (the brief's question): the fast separable form (b) draws; the general form (a) is the truth, and draws only what does not separate. The general form costs about **33 times** more per ray at equal error (section 5).
4. **32-bit is enough** for both, to about 10⁻⁵ r_g on the screen. No 64-bit emulation is needed in the shader.
5. **Metrics that do not separate can share one shader** through a 32 × 8 table of the seven functions (5 kB). Screen error 5×10⁻⁵ r_g or less in two cases of three (section 5).
6. **Very little of this can be seen with a telescope.** Shadow size is known to about 10% for Sgr A* (SECONDHAND [6]). Charge, NUT, Λ, acceleration and magnetic bending are either excluded or far too small in nature. They belong in the interface as physics to explore, labelled.

## 2. What to build

| Group | Metric | Verdict | Why |
|---|---|---|---|
| Real | Minkowski, Schwarzschild, Kerr | **build first** | everything else is compared with these |
| Real | weak field, several masses | **build**, belongs to `lensing-system` | already designed there; this tracer checks it |
| Real | Kerr–de Sitter | small addition | same kernel; invisible at the true Λ (ΛM² ≈ 10⁻²⁶ for M87*, DERIVED) |
| Real | hole in a halo | **do not build as a metric** | the engine's halo already bends light weakly; near the hole it only shifts clocks |
| Allowed | charge (Reissner–Nordström, Kerr–Newman) | small addition | same kernel. Natural charge is under about 10⁻⁸ M (DERIVED from the Wald charge 2BJ, PRIOR) |
| Allowed | NUT | small addition | same kernel plus one cross product; the most striking picture of all |
| Allowed | acceleration (C-metric) | wait | same kernel, but a string on the axis and no true distant sky |
| Allowed | Melvin, Ernst | wait | not flat far away; does not separate; natural B is about 10⁻⁸ (30 G at M87*, DERIVED) |
| Hypothetical | Kerr–Sen | small addition | same kernel exactly (a cubic force) |
| Hypothetical | wormholes | **build** (Ellis first) | cheap, second sky, best public interest |
| Hypothetical | naked charge and naked Kerr | small addition | same kernel; the capture test goes, a step cap comes |
| Hypothetical | Johannsen | small addition | separates; polynomial force of degree up to 11 |
| Hypothetical | Bardeen, Hayward | small addition | separate; nearly invisible difference |
| Hypothetical | JP, KRZ, quasi-Kerr | after the general form | need the table path |
| Hypothetical | boson star, gravastar, scalar-field singularity | small addition | round, so a one-dimensional table each frame |
| In time | mass changing | **no new metric** | a mass slider is exact enough (below) |
| In time | binary, merger | wait | needs the general form in four dimensions |
| In time | ringdown | wait | a few percent for milliseconds to minutes; no exact light-tracing form is ready |
| Star | quadrupole of a neutron star | wait | Schwarzschild + oblate surface is the accepted short cut below about 300 Hz; more is needed above (SECONDHAND [8]) |
| Inside | falling through a horizon | small addition | one sign in the record |

**Changing mass.** Evaporation of a hole of 10¹⁵ g changes M by about 10⁻⁴⁴ of itself per GM/c³ (DERIVED from Hawking's rate, PRIOR). Accretion at the Eddington rate takes about 5×10⁷ yr. So a primordial hole is Kerr with a mass that depends on time, and Vaidya is needed only to show that this is right. Both signs are in the reference.

## 3. The common form

### 3.1 General (truth)
Position **x** = r **n** and momentum **p** as Cartesian-like vectors, E = −p_t, L_z = x p_y − y p_x, q = **n·p**:

    2H = Ctt E² + 2 Ctp E L_z + Cpp L_z² + D q² + 2 q (S E + T L_z) + G |x × p|²

Seven functions of (r, z = cos θ). Hamilton's equations need their two derivatives and nothing else.
- **No poles.** L_z²/sin² θ never appears: it is inside |x × p|², and Cpp keeps only the regular rest.
- **No horizon singularity.** For separable metrics, S and T come from the change to infalling (or outgoing) null time; the 1/Δ terms cancel in algebra, not in rounding.
- **Which slicing:** a camera **outside** traces backwards in time, so its rays run into the *past* horizon: use sign s = +1. A camera that is falling **inside** needs s = −1. The wrong choice does not give a wrong picture. It makes shadow rays creep at the horizon and costs steps.
- **Wormholes and r < 0 use the same chart.** With r = ρ − c/ρ, all of −∞ < r < ∞ maps to ρ > 0. The far sky is ρ → 0. Crossing the mouth is an ordinary step.
- Binaries and a mass changing in time have no symmetry. They use H(t, **x**, **p**) with all eight derivatives.

### 3.2 Separable (fast)
All of these have Σ·2H = A₅Δ p_r² − (F E − W L)²/Δ + P p_θ² + (χE − ξL)²/(P sin²θ). With 𝒦 Carter's constant, u = 1/r, Mino time, E = 1:

    u″ = ½ dU/du,        U(u) = A₅ u⁴ [(F − W L)² − Δ 𝒦]
    n″ = −Q(z) n + ½Q′(z)(ẑ − z n) − J′ (n × n′)
    φ′ = W(F − W L)/Δ + [J(ξ − P)/(1 − z²) − ξa]/P
    J(z) = J₀ + J₁ z  matching −(χ − ξL) at both poles,   Q(z) = P𝒦 + 2aJ − a²(1 − z²)

The direction law is new here (DERIVED, tested to 4×10⁻⁹): for any polynomial P and any NUT charge the position stays a unit vector with no singular term. **The NUT charge acts on the direction as a magnetic monopole acts on a charge**: that is the J′ term. With J′ = 0, Q = q + a²z² this is the Kerr form of `black-holes.md` 3.1.

| Family | F | W | Δ | degree of the force u″ |
|---|---|---|---|---|
| Plebanski–Demianski, all of it | r² + (a + l)² | aξ | quartic | **3** |
| Kerr–Sen, 2b = Q²/M | r² + 2br + a² | a | r² + 2br − 2r + a² | **3** |
| Johannsen | (r² + a²)(1 + α₁₃/r³) | a(1 + α₂₂/r²) | Kerr's | 9, or 11 with α₅₂ |
| Bardeen, Hayward with spin | r² + a² | a | r² − 2m(r) r + a² | not polynomial: evaluate m(r) |

**Trap found.** The camera's "towards the hole" axis must be the gradient of r. The coordinate vector ∂/∂r tilts by a/r between slicings and slides the whole picture sideways by about one spin length. The shadow edge test catches it.

### 3.3 Which path draws which metric
- **Round and static** (Schwarzschild, charged, Bardeen, Hayward, dilaton, naked scalar, boson star, gravastar, Ellis): every ray lies in a plane. A table of 256 directions against impact, rebuilt each frame, does the whole sky (also proposed in `lensing-system.md`).
- **Separable** (above): the fast kernel per ray.
- **Neither** (JP, KRZ, quasi-Kerr, Melvin, spinning wormhole with θ-dependent functions, binaries): the general form. Teo's wormhole with functions of r only does separate (DERIVED), but is drawn by the general form here.

## 4. The metrics one by one

Values are DERIVED by `cost.py props` in units of M. "Shadow" is the width on the equator for a distant viewer at 90°; Schwarzschild is 10.392. Rays: P = plane table, S = separates (Carter constant exists), G = general form only. All stationary ones conserve E and L_z.

| Case | horizons | light ring with / against spin | innermost orbit | shadow | rays |
|---|---|---|---|---|---|
| Schwarzschild | 2 | 3 | 6 | 10.392 | P |
| Kerr a = 0.6 | 1.8, 0.2 | 2.189 / 3.630 | 3.829 | 10.154 | S |
| Kerr a = 0.9 | 1.436, 0.564 | 1.558 / 3.910 | 2.321 | 9.677 | S |
| Kerr–dS a = 0.6, Λ = 3×10⁻⁴ | 1.801, 0.2; cosmic 99.0 | 2.190 / 3.629 | 3.861 | 10.170 | S |
| Charged Q = 0.95 | 1.312, 0.688 | 2.167 | 4.280 | 8.352 | P |
| Kerr–Newman 0.6, 0.7 | 1.387, 0.613 | 1.594 / 3.313 | 2.552 | 8.951 | S |
| Kerr–NUT a = 0.6, l = 0.5 | 1.943, 0.057 | 2.437 / 3.826 | 4.486 | 10.889 | S |
| Accelerating a = 0.6, 0.012 | 1.8, 0.2; far 83.3 | 2.189 / 3.627 | 3.866 | – | S (light only) |
| Melvin B = 0.015 | 2 | 3.002, and one far out | 5.834 | 10.382 | G |
| Halo 10 M within 100 M | 2 | 3.003 | 5.855 | 11.490 | P |
| Bardeen g = 0.75 | 1.299, 0.874 | 2.358 | 4.898 | 9.144 | P (S with spin) |
| Hayward 0.75 | 1.5, 1.151 | 2.677 | 5.608 | 9.870 | P (S with spin) |
| Kerr–Sen a = 0.6, Q = 0.8 | 1.0, 0.36 | 1.155 / 2.927 | 1.910 | 8.609 | S |
| Johannsen a = 0.6, α₁₃ = 3 | 1.8, 0.2 | 2.586 / 3.908 | 5.392 | 11.330 | S |
| Johannsen–Psaltis a = 0.6, ε₃ = 2 | see below | 1.884 / 3.570 | 2.868 | 9.439 | G |
| KRZ reduced, δ₁ = 0.6, δ₄ = 0.3 | 1.8 | 2.145 / 3.406 | 3.250 | 9.494 | G |
| Naked charge Q = 1.04 | none | 1.795 and 1.205 | 3.723 | 7.628 (a bright rim, not dark) | P |
| Naked Kerr a = 1.05 | none | – / 4.044 | 0.676 | open | S |
| Scalar field γ = 0.45 | none (surface singular) | none | 5.471 | dark spot, no ring | P |
| Gravastar, shell 2.1 | none | 3, and 2.1 (stable) | 6 | – | P |
| Boson star φ₀ = 0.05 | none | none | none: stable to the centre | – | P |
| Quasi-Kerr a = 0.3, ε = 0.3 | hidden in the star | – / 3.137 | 4.101 | – | G |

Ergosphere: Kerr on the equator 2.0 for every spin. Kerr–Newman 1.714, Kerr–NUT 2.118, Kerr–Sen 1.36, KRZ case 1.943. In general r where Δ = a²P sin²θ for the first family. None without spin.

### 4.1 Real or expected
- **Minkowski.** No bending. Gas cannot orbit, so the test disc is held at rest.
- **Weak field, several masses.** ds² = −((1 − U/2)/(1 + U/2))² dt² + (1 + U/2)⁴ d**x**², U = Σ mᵢ/rᵢ. Exact for one mass; second-order error for more.
- **Kerr–de Sitter.** Δ = (r² + a²)(1 − Λr²/3) − 2r, P = 1 + Λa²z²/3, ξ = 1 + Λa²/3. The light ring of the non-spinning case stays at 3 whatever Λ is (tested). **New visible fact:** the disc ends *outside* too. Beyond an outermost stable orbit gas is pulled away (12.8 at Λ = 3×10⁻⁴; that such an orbit exists is SECONDHAND [9]). Not flat far away: a static camera sees the shadow go to zero at the horizon of the universe, while one moving with the expansion does not (SECONDHAND [10]). Exact shadows in a matter-filled expanding universe are not known; use de Sitter plus the camera's motion.
- **Halo around a hole.** f = (1 − 2/r) e^Υ, mass m(r) = 1 + M_h r²/(a₀ + r)² (1 − 2/r)² (form of Cardoso and others 2022, PRIOR). Radial pressure is exactly zero (tested), as it must be for matter on circular orbits. For a real galaxy M_h/a₀ is near 5×10⁻⁷, so the effect is a shift of clocks of that size.

### 4.2 Allowed, not expected
- **Charge.** Δ gains Q². Range a² + Q² ≤ 1 for a horizon. Light ring 3/2 [1 + √(1 − 8Q²/9)]; at Q = 1 the shadow half-width is exactly 4 and the innermost orbit 4 (tested). Smaller, brighter-edged shadow. EHT limits: Q under about 0.8 to 0.9 (SECONDHAND [5]).
- **NUT charge l.** Σ = r² + (l + a z)². Any l. The metric has a line of trouble on the axis (Misner string), removed here by changing gauge between hemispheres; the light does not notice. Sky and disc are twisted, the far side of the disc is torn open on one side. Circular orbits on the equator are not true free orbits here (the pull has a vertical part), so the drawn disc is a convention.
- **Acceleration α.** Conformal factor Ω = 1 − αrz; light ignores Ω, gas and redshift do not. A second horizon near 1/α. One half-axis carries a cosmic string, seen as a seam in the sky.
- **Whole family with Λ, l, α, a and both charges** was implemented and passes the field equations. Range: Δ must have its horizon roots and P must stay positive.
- **Melvin.** Λ_B = 1 + B²r² sin²θ/4 multiplies (t, r, θ) and divides φ. Light rings solve 3B²r³ − 5B²r² − 4r + 12 = 0; both vanish above B = 0.189 (DERIVED, tested). Magnifies the hole sideways. Not flat. Spinning (Ernst–Wild) not built: its known form has a conical fault on the axis (SECONDHAND [7]), and rays there are chaotic (SECONDHAND [7]).

### 4.3 Hypothetical (say so in the interface)
- **Bardeen** m(r) = r³/(r² + g²)^1.5, **Hayward** m(r) = r³/(r³ + 2g²). Horizons only for g ≤ 4/√27 = 0.770, in both (tested). The spinning versions come from a recipe, not from a theory.
- **Kerr–Sen.** Pictures close to Kerr–Newman of similar charge. Highly charged holes of this type are disfavoured for M87* (SECONDHAND [5]).
- **Johannsen.** α₁₃ changes the shadow size, α₂₂ its shape, α₅₂ only the radial step, ε₃ only gas and redshift, not light (DERIVED from the form: it sits in the conformal factor). Needs α₁₃ > −r₊³ (SECONDHAND [3], and the same as asking F > 0).
- **Johannsen–Psaltis.** g_tt and g_rr multiplied by 1 + h, h = ε₃ r/Σ². With no spin the light ring is at 3 − ε₃/18 (SECONDHAND [4], reproduced). For ε₃ ≠ 0 with spin the horizon may be open or missing, so rays are stopped at 1.01 r₊ of Kerr. One search summary says the innermost orbit does not move from 6 without spin; the tracer gives 5.989 at ε₃ = 0.05. **Unresolved.**
- **KRZ.** Only a reduced form: Kerr exactly at zero, with δ₁ on N², δ₂, δ₃ on W, δ₄, δ₅ on B. A published note says the original paper's expression misses the Kerr limit (SECONDHAND [3]). Take the corrected one before trusting a parameter value.
- **Naked singularities.** Charged with 1 < Q² ≤ 9/8: two light rings and a transparent centre, because the centre repels light. Over-spun Kerr: most light that nears the ring turns back out; the window to the second sheet is a thin sliver. Some rays wind for thousands of steps, so the step cap decides those pixels. Scalar field (γ < 1/2): no light ring, so a soft dark spot. The EHT team says such objects predict shadows too small for Sgr A* (SECONDHAND [6]).
- **Boson star.** Solved here by shooting: φ₀ = 0.05 gives mass 0.610 and frequency 0.895 in the field's units, just under the known maximum mass 0.633 (PRIOR). No horizon and no light ring: a dim centre only if the gas is missing. Fast-turning compact ones can mimic Kerr pictures (SECONDHAND [11]), not built.
- **Gravastar.** De Sitter inside a thin shell. Transparent here, so inner light rings show. A real shell would presumably absorb or shine; nobody knows.
- **Wormholes.** Ellis: r² = ℓ² + b², no mass, bend exactly 2K(b/B) − π (tested), rays with impact below b go through (tested). With redshift e^(−m/r) and rotation 2J/r³ (after Teo, PRIOR) it has gas orbits. The film version with a long throat (three lengths) is in the code. All need matter with negative energy. Morris–Thorne types are excluded for Sgr A* by their small shadow (SECONDHAND [6]).

### 4.4 Changing in time
- **Vaidya.** m(v), v = t ± r. Exact; the source is pure outgoing or infalling light (tested). Linear m(v) has an exact shadow formula (SECONDHAND [10]); not compared yet.
- **Binary.** Sum of two boosted Kerr–Schild holes. A single boosted spinning hole is exact (tested to 10⁻⁸). For a pair, the leftover Ricci tensor times d² falls as the pair widens (tested from d = 6 to 40), so it is a sketch when close. Published work says it degrades below about 8 M (SECONDHAND [2]), and overestimates accretion by about 10% against full simulations (SECONDHAND [2]).
- **Merger.** Leading-order shrinking orbit, blended into Kerr a = 0.69 below 4 M. Without ringing. Label "sketch" in the interface. The true remnant frequencies agree with Kerr to within a few percent for the strongest mode (ABSTRACT [12]).

### 4.5 Neutron star
Quasi-Kerr: Kerr plus the first-order quadrupole of Hartle and Thorne, Q = −(a² + ε). Tested: error grows as ε² exactly. It breaks down at r = 2, inside any star. The surface is a hit test at R(1 + o cos²θ). Pulses, caps and spectra belong to `compact-objects`.

### 4.6 Inside
- **Crossing the horizon is uneventful** in the null slicing: no step changes, no colour jump. The shadow does *not* swallow the view. The falling camera still sees the outside sky, squeezed into a bright blue ring to the side and dimmer red behind.
- **At the inner horizon** the light of the outside grows without limit. Real holes have no such calm interior: the growing energy changes the space itself ("mass inflation", SECONDHAND [13]). Stop the camera at 1.05 r₋, and say that below r₊ the vacuum picture is trusted only near the horizon.
- Rays that lead back to the hole's own past are drawn black. A hole formed by collapse shows the last dim light of the star there.

### 4.7 Gas
Any metric, from the (t, φ) block g_tt, g_tφ, g_φφ on the equator and its derivative (`orbits.py`):

    Ω = [−g′_tφ ± √(g′_tφ² − g′_tt g′_φφ)]/g′_φφ      u^t = [−(g_tt + 2Ωg_tφ + Ω²g_φφ)]^−½
    innermost orbit: dE/dr = 0        plunging gas: keep E, L of that orbit, take u^r from 2H = −1
    disc flux: F ∝ −Ω′/(√−g₃ (E − ΩL)²) ∫ (E − ΩL) L′ dr      (the Page–Thorne rule for any metric)

Tested against closed forms for Kerr and, for the flux, Schwarzschild (0.2%).

## 5. Cost, error and precision

View: 24 r_g wide from r = 50 at 80°, every pixel traced. Error in r_g on the screen, 99% of rays. With a 600-pixel shadow one pixel is 0.017.

| Method | setting | steps | 99% error, 64-bit | 32-bit |
|---|---|---|---|---|
| Fast, Kerr a = 0.9 | N = 6 | 11 | 0.016 | 0.016 |
| | **N = 10** | **18** | **0.0016** | 0.0016 |
| | N = 20 | 35 | 9×10⁻⁵ | 9×10⁻⁵ |
| | N = 40 | 70 | 6×10⁻⁶ | 8×10⁻⁶ |
| General, Runge–Kutta 4 | h = 0.3 r | 41 | 0.0054 | 0.0054 |
| | **h = 0.2 r** | **61** | **0.0009** | 0.0009 |
| | h = 0.05 r | 238 | 3×10⁻⁶ | 9×10⁻⁶ |
| | h = 0.025 r | 474 | 5×10⁻⁷ | 1×10⁻⁵ (rounding floor) |

Kerr–Newman gives the same numbers to a few percent. h is also divided by √(1 + 6/r). No ray changed between captured and escaped in any of these runs.

**Operations** (DERIVED; additions and multiplications, division counted as one):

| | per evaluation | per ray at about 0.1 pixel |
|---|---|---|
| Fast, any polynomial-3 family | 19, or 31 with NUT; step in all ≈ 150 | 18 steps ≈ **2.7 k** |
| General, seven functions and both derivatives | 248 Kerr to NUT-dS-charged; 190 Kerr–Sen; 250 Johannsen; 265 JP; 338 KRZ; 448 quasi-Kerr; 125 Melvin; 142 wormhole; 49–116 round ones | |
| … plus Hamilton's equations | 118 | 61 × 4 × 366 ≈ **90 k** |
| Binary | about 5 metric evaluations and one 4 × 4 solve | several times that |

So the general form costs about 33 times the fast one: 3.4 times more steps, 1.3 times more evaluations a step, 7 times the work in each. It could be cut two or three times by reverse-mode derivatives and Mino time. Not tried.

**Table for the non-separable ones.** Store Ctt, Ctp, Cpp, D, G with Kerr's Δ divided out, in (1/r, z²), bicubic:

| Table | JP | KRZ | quasi-Kerr | Kerr | halo |
|---|---|---|---|---|---|
| 16 × 6 | 1×10⁻³ | 8×10⁻⁵ | 0.02 | 2×10⁻⁵ | fails |
| **32 × 8** (6.8 kB with padding) | 5×10⁻⁵ | 7×10⁻⁶ | 1×10⁻³ | 4×10⁻⁶ | fails (0.08) |
| 64 × 12 | 6×10⁻⁶ | 2×10⁻⁶ | 8×10⁻⁵ | 3×10⁻⁶ | fails |

99% screen error in r_g. The halo fails because its size (100 M) falls between rows; it needs none of this. A bicubic read is about 490 operations, so the table saves no arithmetic. It buys **one shader for every such metric** and constant cost. Rebuild when a slider moves: 340 evaluations, about 0.15 million operations. That is nothing.

**A frame.** About 0.5 million rays at 3024 × 1890: one per 8 × 8 pixels plus 7.5% refined at the shadow edge, disc edge and light rings (share from `lensing-system.md`).

| Path | operations a frame | verdict (assuming a sustained 10¹² a second, PRIOR, not measured) |
|---|---|---|
| Plane table | 8 M | free |
| Fast kernel | 1.4 G | about 1.4 ms: fits |
| General kernel | 45 G | about 45 ms: does not fit |

For the general kernel: keep the traced directions while the camera and metric hold still, and rebuild one sixteenth of the grid a frame while they move; draw the nearest Kerr-like metric meanwhile. For a slowly flying camera this shows as a lag, not an error. A real-time viewer for arbitrary metrics reports 1080p at 30 frames a second on an RX 6700 XT (SECONDHAND [1]), which agrees in order of magnitude. GRay and Odyssey report about 1 ns per step per ray on 2013–2016 cards (SECONDHAND [1]).

**Step control.** Fast: h = (2/N)/√(1 + (𝒦 + L²)/8 + ¾u|dF/du|), F the force beyond its linear term. General in the shader: h = η r/√(1 + 6/r). General in the reference: adaptive fifth order, about 52 steps and 330 evaluations a ray at tolerance 10⁻⁶. Always a step cap: naked singularities trap light.

## 6. Joining the weak field

Far outside, the bend of any flat metric is

    bend = 4M/b + (c₂ ∓ 4aM)/b² + O(b⁻³)      minus for light going round with the spin

| | c₂ (DERIVED by tracing) |
|---|---|
| Schwarzschild, Kerr, KRZ, Bardeen | 15π/4 = 11.781 |
| Charge, and Kerr–Sen | 11.781 − ¾πQ² |
| Johannsen | 11.781 − ¼πα₅₂ |
| Scalar field γ = 0.5 | 9.30 |
| Ellis wormhole | first term 0, c₂ = πb²/4 |

- `trace.far_kick` measures M, c₂ and the spin term with two 64-bit rays when a slider moves. **Put c₂ and 4a in the lens record**, or a charged hole shows a seam at the hand-over.
- With them the next term is 128/3 b³ for no spin: under 0.05 pixel (2.7×10⁻⁵ rad) beyond b ≈ 120. With 4M/b alone the limit is b ≈ 660 (spin zero).
- `trace.leave` returns what the march needs: isotropic-like position, direction for an observer at rest, and p_t. It is the same in every slicing (tested).
- **Not flat:** Λ, acceleration, Melvin. Their record has flat = 0: the weak rule is off, and the sky is read at a finite sphere, hit exactly (landing one step late draws visible rings).
- NUT is flat only locally: the twist 4l stays at any distance, so the weak rule needs a turn of the image as well as a kick. Not built.

## 7. What `cloud/compact-objects` must change

Read at commit a6f03be5, treated as data. Its emission code assumes Kerr in five places. The general rule needs four inputs at a sample: **position x, photon momentum p_a (E = 1 at infinity), the metric there, and the gas four-velocity uᵃ**. Then

    w = p_a uᵃ          ν_emitted = ν_infinity · w          g = ν_seen/ν_emitted = (p_a uᵃ)_camera / w
    dτ = w α(ν_em) dλ       dI/dλ = j(ν_em)/w²  (I/ν³ form)       dλ = Σ dτ_Mino      (Σ/Ω² with acceleration)

| Now | Change |
|---|---|
| `disc.py:44` `g_circular(r, lam, a)` = 1/(uᵗ(1 − Ωλ)) | `shift(p, u) = (p·u)_cam/(p_t uᵗ + p_φ u^φ + p_r uʳ)`. The missing p_r uʳ term is needed for plunging gas and winds |
| `disc.py:9–13` `omega`, `ut`, `energy`, `angmom`, `efficiency` in closed Kerr form | read a per-metric table (r, Ω, uᵗ, E, L), built by `orbits.disc_table` |
| `disc.py:16–23` `shape`: Page–Thorne closed form for Kerr | the same table's flux column; the general integral of 4.7. Keep the closed form as a test |
| `disc.py:18, 23, 56, 71` and `rays.isco` as the inner edge | `orbits.inner_edge`: may be the innermost orbit, a throat, a surface or zero. Add an **outer edge** for Λ and acceleration |
| `disc.py:33` `t_eff` from λ and efficiency | efficiency = 1 − E(inner edge)/E(far). It may be undefined (boson star, wormhole): then drive by accretion rate, not by L/L_Edd |
| `hotflow.py:12` `inverse_metric(r, c2, a)` | take (g^tt, g^tφ, g^φφ) from the record: g^φφ = Cpp + G/sin²θ |
| `hotflow.py:17` `velocity(...)` returns u_t, u_φ only, from l(R) | keep l(R), but normalise with the metric passed in, and return all four components so that gas can fall |
| `hotflow.py:40` `w = ut − up·λ` | `w = p·u` with four terms |
| `hotflow.py:41` `ds = (r² + a² cos²θ) h` | `ds = Σ h`, Σ from the metric. NUT, Kerr–Sen and Johannsen each have another Σ. In the general form dλ is the step itself |
| `hotflow.py:37` and `rays.py:64` horizon from a | capture radius from the record; none for wormholes and stars |
| `rays.py:57` takes a and flips its sign for backward rays | here rays are traced with the true metric and past-directed momentum, w = −u + d, so there is **no sign flip**. Use one rule only: a code that flips *and* gets true p would mirror the shadow |
| `rays.py:25, 34` `camera_infinity`, `camera_local` | `trace.tetrad` and `launch`: any observer in any metric. For a > 0 in both, pictures agree (approaching side on the left, spin up) |
| `rays.py:99` the visit record holds u, n and Mino h | add p_t, p_r, L_z and Σ, or simply (x, p, dλ). Disc, hot flow and jets then never see which metric or integrator made the ray |
| `neutron.py:10` `Star` uses Schwarzschild | fine as it is. Use the general form only for the quadrupole |
| `lenses.py:91` `miss_bend` 4/b + 15π/4b² | read c₂ and 4a from the record |

`cloud/lensing-system` already compared its rays with this tracer and agrees to 10⁻⁸. Its three requests (leave, second-order term, flat flag) are answered in section 6.

## 8. What we must build

Checked in the code at this branch. "Near" means the shadow is larger than a few pixels.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest → better |
|---|---|---|---|---|---|---|---|---|
| Metric record | mass, exact Schwarzschild and Kerr edge only, for tests: `physics/lensing/compact.ts:14, 47` | the record below | family, sliders; no seed (spin comes from the hole's own seed) | 128 B a hole | CPU, on change | always | nested frames | M, a → all of it |
| Fast kernel | none in shaders; today's lens is a screen-space bend, `sky-and-lensing/lens-model.wgsl:61` | u″ cubic, n″ quadratic, NUT term | record, entry state | step stack of the bent path (`lensing-system`) | 2.7 k a ray | near | bent path pass | Kerr → coefficients |
| Plane table | – | 256 directions and delay against impact | record, camera radius | 4 kB | 8 M a frame | near, round metrics | record | Schwarzschild → any A(r), B(r) |
| Second sky | one sky lookup, by direction | a side bit in the ray result and a second sky set | seed of the far side | one more sky | one lookup | near | bent path | plain far sky → another galaxy |
| Orbit table | – | Ω, uᵗ, F, inner and outer edge | record | 256 × 16 B = 4 kB | CPU, about 10⁵ operations | near | `orbits.py` rule | Kerr → any |
| Emission by p·u | – | inputs of section 7 | x, p, metric, u | – | 10 operations a sample | near | compact-objects | disc → winds |
| Second-order kick | closed form in `lensing-system` | c₂, 4a, flat bit | record | in record | 3 operations | middle | lens list | – |
| General kernel | – | seven functions, table read, RK4 | 32 × 8 table | 7 kB | 90–140 k a ray, spread over 16 frames | near | fast kernel first | one table shader → direct code per family |
| Inside view | – | slicing sign, falling camera frame | camera four-velocity | – | as the kernel | r < r₊ | fast kernel in null slicing | stop at the horizon → go to 1.05 r₋ |
| Four-dimensional kernel | – | binary, merger | two holes, orbit, t | 128 B | several 100 k a ray | near | general kernel | two exact turns in order (exists in `lensing-system`) → this |

**Record** (32 floats = 128 B, std430):

    struct Metric {
      kind_flags : vec4u,   // path (plane, fast, general), slicing sign, flat bit, hypothetical bit
      scale      : vec4f,   // M in metres, capture u, step constant, map constant c (second sheet)
      delta      : vec4f,   // u^4 Delta = d0 + d1 u + d2 u^2 + d3 u^3 ...
      delta4_a   : vec4f,   // d4, a, NUT l, xi
      polar_F    : vec4f,   // a3, a4 of P; b (F = r^2 + b r + F0), F0
      far        : vec4f,   // 4M, c2, 4aM, far-sky index
      dev        : vec4f,   // alpha13, alpha22, alpha52, table index
      conformal  : vec4f }  // alpha a/omega, alpha l/omega, eps3, spare: used by gas only

**WGSL outline**

    fn ray_constants(m, x, p) -> Ray      // E, L, K; then U coefficients g1..g3, Q coefficients q0..q2, J0, J1
    fn accel(r: Ray, u, n, nd) -> vec4f { // force on u, force on n
      let z = n.z;
      let fu = u*(r.g1 + u*(r.g2 + u*r.g3)) + r.g0;
      let q  = r.q0 + z*(r.q1 + z*r.q2);  let hq = 0.5*r.q1 + z*r.q2;
      return vec4f(fu, -(q + hq*z)*n + vec3f(0,0,hq) - r.sJ1*cross(n, nd)); }
    fn step(...)      // Nystrom 4: three accel, one azimuth rate each; cubic between ends for the march
    fn gas_shift(m, x, p, u4) -> f32      // section 7
    fn general_step(...)                  // RK4 on (x, p) with seven(rho, z) from code or table

g0 is zero unless Λ or α is present: with them u = 0 is not special, and the ray must be stopped at the outer horizon.

**Interface controls**

| Control | Range (M = 1) | Note shown |
|---|---|---|
| Metric | list in the groups of section 2 | "not expected in nature" or "hypothetical" |
| Mass | 10⁻¹⁶ to 10¹¹ M☉, logarithmic | |
| Spin a | 0 to 0.998; up to 1.1 only under "naked" | needs a² + Q² ≤ 1 (add −l² for NUT) |
| Charge Q | 0 to √(1 − a²); Kerr–Sen to √(2(1 − a)) | natural value under 10⁻⁸ |
| NUT l | 0 to 1 | |
| ΛM² | 0 to 10⁻² (Schwarzschild limit 1/9), logarithmic | real 10⁻⁴⁴ (10 M☉) to 10⁻²⁶ |
| Acceleration | 0 to 0.05 | |
| Magnetic B | 0 to 0.05 | real 10⁻⁸ |
| g (Bardeen, Hayward) | 0 to 0.77 with horizon | |
| α₁₃, α₂₂, α₅₂, ε₃ | −r₊³ (−r₊² for the squares) to 10 | |
| Wormhole | throat 0.1 to 10, redshift mass 0 to 1, J 0 to 0.3 b² | |
| Scalar γ | 0.3 to 1 | |

Clamp by testing for a horizon and for F > 0 after every change; if the horizon goes, switch the "naked" label on. All sliders are live: the longest rebuild (table, orbit table, two far rays) is a few million operations on the CPU.

**Build order**
1. Record, and the fast kernel with its nine coefficients from the first day. Test: Kerr shadow edge, then the Fast tests below.
2. Orbit table and p·u emission, so no later metric touches the disc code.
3. c₂, spin term and flat bit in the lens record.
4. Sliders: spin, charge, NUT, Kerr–Sen, naked cases with step cap.
5. Plane table; Ellis wormhole with a second sky; regular holes, boson star, gravastar.
6. Falling camera: slicing sign.
7. General kernel with the table: JP, KRZ, quasi-Kerr, Melvin.
8. Binary and merger, after the two-turn rule of `lensing-system` has been judged not enough.

## 9. Reference code and tests

| File | Holds | Exact or approximate |
|---|---|---|
| `spacetimes.py` | all line elements, records, table | see the `status` of each |
| `trace.py` | general tracer, cameras, leave, far kick | exact equations; adaptive error |
| `fast.py` | separable kernel, 64 and 32-bit | exact equations; fixed step |
| `orbits.py` | horizons, light rings, orbits, disc | exact, table steps 0.2% |
| `curvature.py` | Ricci tensor by eighth-order differences | about 10⁻¹² |
| `cost.py`, `results/` | operation counts, precision, tables, properties | measured |
| `draw.py`, `sheets.py`, `scenes.py` | pictures | colour from blackbodies; far haze is decoration |

Tests, all in `tests/`:
- **Field equations:** vacuum, Λ, charge (Rainich conditions, so no field needed), matter type for scalar, halo and Vaidya; quasi-Kerr first order; binary error against separation.
- **Conserved:** null condition, energy and L_z for 22 cases; Carter's constant for four separable families, and its *failure* in quasi-Kerr.
- **Exact:** Schwarzschild bend at b = 10 (0.590396, to 2×10⁻⁶); weak bend to third order; Ellis bend by elliptic integral; shadows of Schwarzschild, Kottler, charged, scalar, Bardeen, Hayward, halo to 10⁻⁷; both equatorial edges of Kerr, Kerr–Newman, Kerr–Sen and Johannsen.
- **Limits:** every family back to Kerr or Schwarzschild as its parameters vanish.
- **Two coordinate systems:** Boyer–Lindquist against null slicing for seven families; Kerr–Schild Cartesian, a separate formula, for Kerr; isotropic for Schwarzschild; the folded chart.
- **Fast against general:** eight cases, no ray with another fate.

## 10. How others do it (all SECONDHAND)

| Work | Method | Reported | What we take |
|---|---|---|---|
| James and others 2015, wormhole and DNGR papers [14] | three-length wormhole; ray bundles | film renderer | the long-throat form; filter by the bundle |
| Verbraeck and Eisemann 2021; Zeilstra 2023 [1] | adaptive grid of directions, reused as the camera turns | grid up to 8× faster in the thesis | coarse grid plus refinement |
| AART, Cárdenas-Avendaño and others [1] | exact Kerr rays on a grid fitted to each light ring | movies in under 5 min on a PC | refine by ring order |
| `20k/geodesic_raytracing` [1] | any metric, 2nd-order Verlet, adaptive step | 1080p at 30 fps, RX 6700 XT | step control matters most |
| GRay, Odyssey, MALBEC [1] | general or Kerr, Runge–Kutta | about 1 ns a step | order of cost |

**What procedural versions usually get wrong** (DERIVED or PRIOR): the shadow mirrored by a sign; the picture shifted by the tilted camera axis; the same Kerr disc pasted into every metric, though the inner edge moves from 1.9 to 6; a warp of the finished picture instead of traced rays; Λ shown at 10²² times its value with no note; a wormhole drawn as a flat window.

## 11. Weakest points

1. No paper was opened. JP, KRZ and Teo forms need one comparison with print; the KRZ form is reduced on purpose.
2. No GPU run. The frame costs assume a rate nobody here measured.
3. The binary is a sketch when close, and the merger has no ringing. Its light error against a true simulation is unknown.
4. NUT needs its own far rule; not built. Its disc is a convention.
5. The table path is slower per evaluation than direct code; whether fetches or arithmetic win on an M3 is open.
6. Quasi-Kerr is first order: do not use it above ε ≈ 0.5 near the surface (PRIOR). One picture uses 3 to make the effect visible and is not quantitative.
7. The boson star's table is linearly resampled; the halo and gravastar have only been traced, not checked against published pictures.

**Downloads to ask for** (small, and only if arXiv is opened to this environment): text of 1501.02809 (Johannsen), 1105.3191 (JP), 1602.02378 and 1903.12119 (KRZ and its correction), gr-qc/9803098 (Teo), 1502.03809 (wormhole film), 2403.13308 (binary), 2201.03274 (Vaidya shadow), 2105.09343 and 2311.09484 (EHT limits).

## 12. Sources

All reached only through search summaries, except where marked. No held-out galaxy was used; M87*, Sgr A* and gravitational-wave events only.
1. GRay arXiv 1303.5057; Odyssey 1601.02063; MALBEC 1803.08320; github.com/20k/geodesic_raytracing (read as a description only); Verbraeck and Eisemann 2021; Zeilstra, TU Delft 2023; AART 2211.07469
2. Binary metric: Combi and Ressler 2403.13308; Combi and others 2103.15707; GIZMO binary metric 2603.00224
3. Johannsen 1501.02809; bound on α₁₃ in 1807.10243; relxill_nk 1902.09665; KRZ 1602.02378, 1903.12119, 2106.11658
4. Johannsen–Psaltis 1105.3191; light ring in 2511.03144 and related
5. Charges and M87*: Kocherlakota and others 2105.09343; 2108.01533; 2305.15446
6. EHT Sgr A* papers I (2311.08680) and VI (2311.09484); regular metrics 2207.00078
7. Magnetised holes: 2505.11629, 2104.12304, 2104.09577, 1508.01152
8. Neutron stars: Morsink and others astro-ph/0703123; 1305.6615; Loktev and others 2009.08852; Psaltis and Johannsen 1011.4078
9. Outermost orbits with Λ: 1909.06755
10. Expanding universe: 2001.04231, 1804.04898, 1912.07495, 2510.19857; Vaidya: Solanki and Perlick 2201.03274
11. Boson stars: Vincent and others 1510.04170; Olivares and others 1809.08682
12. GW250114: abstracts of 2509.08054 and 2509.08099 as quoted by the search
13. Interior: McMaken and Hamilton 2102.10402; 1812.07705; 2008.04384
14. James and others 1502.03808, 1502.03809
