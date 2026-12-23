# Jets, lobes, tori and winds (23 Dec 2026)

Labels: READ (full text) · ABSTRACT · SECONDHAND (search extract, page not opened) · DERIVED (computed here) · PRIOR (memory). **No paper could be opened in this session**: the machine's network rules refused arxiv.org, ar5iv and author pages, and only a search service answered. So nothing here is READ. Every number from a paper is SECONDHAND and must be checked before it is used as a hard limit. The brief asked for 15 rendering sources read in full; this document has the sources but not the full reading.

Discs belong to `disc-volume`. Hole masses, activity, broad lines, dust edge and P_jet are in `black-holes.md` section 1 and `compact-objects.md` section 5.

## 1. How others draw it

| Source | What it draws, and how | Cost | Wrong or missing | We take |
|---|---|---|---|---|
| Interstellar / DNGR [1] | Ray bundles through a spinning hole; thin, thick and voxel discs; layers blended; lens flare simulated apart from the scene | film farm | Doppler and beaming left out on purpose, so not a true disc | glare as a separate, named step; bundles for clean edges |
| Bruneton 2020 [2] | Real-time hole with thin disc from precomputed tables; points kept as points | real time on a GPU | no volume, no jet | point sources never marched |
| wgpu hole renderer [3] | March on bent rays, noise disc | 400 steps a pixel, "dedicated GPU" | step count far above need | step size from local width, not fixed |
| Browser and hobby holes [4] | Swirling noise on a disc; jets as glowing cones | not given | cones with fixed brightness, no beaming, seams from angle coordinates | noise in unrolled 3D coordinates, never in angles |
| NASA jet film, Tanner and Weaver [5] | Volume picture of a simulated weak jet in a galaxy; 12 states 50,000 yr apart | 127,232-core machine for the flow | colours are labels, not light | the jet needs its galaxy round it to be read |
| NASA plunge film [6] | Ray-traced hole | 10 TB, 5 days on 0.3% of 129,000 cores | – | – |
| yt and the physics of volume rendering [7][8] | Same transfer equation, with either painted transfer functions or real emission and absorption | CPU | painted layers look like onion shells | real emission only |
| TNG explorer [9] | Back-face pass, then uniform march | interactive on uniform grids | uniform steps waste work on thin objects | bounds per segment |
| Hardcastle and Krause lobes [10] | 3D MHD lobes; synchrotron from the grid's own field and pressure, then projected | cluster | field below grid scale is missing | light = pressure × B_perp^(1+α); inverse Compton is smooth where synchrotron is patchy |
| PRAiSE / BRAiSE [11] | Tracer particles carry age and shocks; Stokes parameters; ray-traced after | cluster | – | age and last shock are the two numbers that set the colour |
| Mukherjee, Bodo, Rossi [12][13] | Relativistic MHD jets; kink bends heads, shear layers mix weak-field jets | cluster | – | two noises of bending: long helical modes and edge rolls |
| Rossi 2008 [14] | Slow family: edge mixing slows the jet | cluster | – | sheath slower than spine, more so with distance |
| GRay, Odyssey, RAPTOR, ipole GPU [15][16] | Synchrotron transfer on bent rays | RAPTOR: 10 CPU cores 10,707 rays/s, one GPU 104,900 rays/s | offline accuracy | covariant step; invariants I/ν³ |
| Nubis clouds [17] | 64–128 samples a ray, 6 light samples in a cone, coarse then fine; later voxels with distance fields | 20 ms → 2 ms (PS4); 2.2–4 ms for voxels | clouds only | big steps outside, small inside; drop fine noise far away |
| Curl noise [18] | Velocity as the curl of noise: no sources by construction | a few noises | needs history for long flow | divergence-free by construction; we use it for the magnetic field |
| Domain warping and demo-scene volumes [19][20] | Noise displaced by noise; 5–7 octaves | – | "gas look" with no direction, no field | warps, but threads must follow the field |

**What makes the good ones good:** structure that has a direction and follows the flow; a wide range of brightness kept through a gentle film curve; thin bright features inside a faint body; colour that means something; a scene behind. **What makes procedural jets bad:** a cone with a sharp side, constant brightness, round noise with no stretching, both sides equal, lobes as balloons, torus as a doughnut with an outline.

## 2. The idea this job adds

Filaments in lobes are magnetic flux tubes [21][22]. Take two noises ψ1 and ψ2 and set **B = f(ψ1, ψ2) ∇ψ1 × ∇ψ2**. Its divergence is zero for *any* f (DERIVED, tested), its lines run along both level sets, and a peaked f makes thin bright threads of varying strength. The strength comes from a hash of the (ψ1, ψ2) cell, so it is constant along a thread, as flux must be. One construction gives thread shape, brightness and polarisation together. It needs no history and no fluid solver. Where a tube is squeezed it becomes stronger by itself.

The coordinates of ψ are the flow's: radius over local width, unrolled angle turned by the twist, and distance stretched along the flow. The same function therefore gives helical threads in a jet, swept-back wisps in a lobe and long combed strands in a tail.

## 3. Measured rules

| Thing | Rule | Label |
|---|---|---|
| Jet shape near the hole | M87: z ∝ r^1.73 to 2.5×10⁵ R_S, then a cone | black-holes.md [22] |
| M87 base | edge-brightened to 7 R_S; apparent opening ~100° at the base, 60° further out; faint central lane; jet to counter-jet 17 ± 6 at 86 GHz | SECONDHAND [23] |
| M87 kpc jet | ~1 kpc long; double helix from ~300 pc to 1 kpc; polarisation highest at the edges, lowest on the axis; HST-1 at 6c apparent, 4c for the sheath | SECONDHAND [24][23] |
| Cygnus A jet | parabolic to kpc scales | SECONDHAND [25] |
| 3C 31 (slow family) | inner cone 8.5° half angle to 1.1 kpc; flare 1.1–3.5 kpc; outer cone 16.75°, projected; 6.7° and 13.1° intrinsic; speed 0.8c, then 0.55c after the flare, 0.25c by 12 kpc; seen at 52° | SECONDHAND [26][27] |
| Edges slower than axis | yes, needed for the sidedness at the edges | SECONDHAND [27] |
| Shock spacing | proportional to Mach number × width; closer together where the outside pressure falls slowly | SECONDHAND [28] |
| 3C 273 knots | 0.3 arcsec wide in a 0.7 arcsec jet; ~0.5 kpc across; α 0.6–0.8 | SECONDHAND [29] |
| Cen A jet | 31 X-ray knots in a continuous faint jet over 4 kpc; X-ray jet narrower than radio; knots stand still or move at ~0.5c; shell round the south-west lobe only | SECONDHAND [30] |
| Cygnus A | bow shock Mach 1.18–1.66, 2.5 at the hot spots; 4.7×10⁶⁰ erg; 2×10⁷ yr; field ≥ 60 µG in lobes; threads ~1 arcsec ≈ 1.1 kpc wide | SECONDHAND [31][32] |
| Hercules A | jets α −0.8; rings, flatter than the lobes, at 55–230 kpc: earlier outbursts | SECONDHAND [33] |
| Fornax A | double shell, dense filaments in a faint cocoon; lobe radius 122–170 kpc | SECONDHAND [34] |
| Free threads | 1.2 ± 0.5 kpc wide and 80 kpc long; α up to 2 | SECONDHAND [35] |
| Brightness skewness of a turbulent field | 0.6 to 1.4 as forcing grows from 64 to 256 kpc | SECONDHAND [36] |
| Tails | NGC 1265: jets bent by the wind merge into one tail with filaments over its whole length | SECONDHAND [37] |
| Tori | open angle ±30° (10% Eddington) to ±50° (1%); columns scatter over almost two decades at one viewing angle; polar dust in a hollow cone in Circinus | SECONDHAND [38][39] |
| Young-star jets | HH 34 and 47: Hα at the shock front, then a cooling zone ~1000 au long in [S II]; fades by half in ~15 yr. HH 111: a chain of small bow shocks. HH 211: layers like an onion, widths a few au at tens of au, tens of au at hundreds of au | SECONDHAND [40][41][42] |

Ageing (PRIOR, standard): ν_b(GHz) = [1590 √B / ((B² + B_IC²) √(1+z) t)]², B in µG, t in Myr, B_IC = 3.24 (1+z)² µG (DERIVED from the CMB energy).

## 4. Target list

What a viewer should be able to see. The last column is filled from our final pictures in section 9.

1. Lobe threads 1–2% of the lobe width, long, curved, following the flow.
2. Threads of unequal strength; a few dominate.
3. Lobe edges sharp near the head and ragged toward the core, with no smooth outline.
4. Colour by age: blue-white hot spots, white head, orange and red near the core.
5. Hot spot with a sharp outer side, plus a second, wider one off the axis.
6. A jet much thinner than its lobe, knotty, bent, and brighter on the near side.
7. Edge-brightened jet base with a dark lane, wrapped round the hole's shadow.
8. Knots with one sharp side and a slow fade on the other, unevenly spaced.
9. Helical threads in the jet; edges more polarised than the axis.
10. Slow-family flare, then a meandering plume that fades outward with no hot spot.
11. Tails that bend together, thicken and redden.
12. Restarted source: small bright pair inside a dim, red, edgeless old pair.
13. X-ray gas with cavities, a brighter rim and a shock outside.
14. Torus made of clouds with no outline; lit inner faces; polar dust glowing in the infrared.
15. Ionisation cones that light the galaxy's own gas patchily.
16. Young-star jet: chain of bow shocks, red-orange, with sulphur light behind hydrogen light, disc shadow at the root.

## 5. The model

**One generator.** Every flow is a list of *tubes*: a bent centreline of nodes, each with radius, twist, speed of spine and sheath, brightness, age and edge softness, plus a list of up to 48 shocks. A jet, a lobe, a tail, a relic and a hot spot differ only in these numbers. All tubes of a source are marched together in one loop, each step set by the narrowest tube present. `field.py`

| Step at a sample | How | Exact or approximate |
|---|---|---|
| Place in the tube | nearest point on the curve, solved between node planes; frame that does not twist | exact for curves gentler than the tube's radius |
| Edge | radius moved by two noises, one of them creased into rolls; soft step | recipe |
| Field | three sizes of flux tubes (section 2) with their Jacobians, plus a wound mean field, squeezed and turned tangential at the edge | each tube set is divergence-free to 0.2% (tested) before the edge squeeze and a strength cap, which are not |
| Strength cap | a tube stops growing once its pressure would beat the gas | recipe; without it the skewness of the brightness is 5.3 instead of 1.7 and threads are 0.31 kpc wide instead of 0.74 |
| Shocks | surface s = s_k ± c·f(q); sharp on the side where gas enters, exponential fade downstream (the gas is faster than the front). c < 0 gives converging shocks (recollimation), c > 0 bows (moving knots, arcs) | recipe with the right one-sidedness |
| Light | pressure × B_perp^(1+α) × δ^(2+α) in each band; B_perp taken in the gas frame | beaming exact (tested) |
| Age | the exact ageing curve of the pitch-angle-scattered electron law, from a 240-entry table | exact curve, approximate break: electrons are assumed to have lived in the mean field |
| Polarisation | Q and U from the same field and light | exact for the ordered part; no Faraday rotation |
| Light travel | the pattern is read at t − depth/c, per sample | exact for the pattern; gives superluminal fronts by itself |
| Time | threads live in patches of finite life carried by the flow, two lives blended; fronts are launched at known dates and move at constant speed | any t can be drawn alone; no history |

**Foot of the jet.** `base.py` follows bent rays of a hole without spin. Stream surfaces R ∝ z^0.58, bright rim and dim spine, field pattern that turns *rigidly* with the hole. Letting it wind differentially destroyed the picture within one light-crossing time: patterns that must hold for ever may only rotate rigidly or live in finite patches. Self-absorption, redshift and beaming are carried exactly along the ray (I/ν³). Spin is left out; it changes the shadow by under 5% (black-holes.md).

**Nucleus.** `nucleus.py`: flared sheet with six octaves of log-normal noise in spiral coordinates, a melting edge that is nearer in the equator because the disc shines less that way, and wisps along a hollow cone. Density falls smoothly to nothing, so there is no outline from any angle. A spherical table holds the exact optical depth from the centre, so shadows and rays are right. Dust temperature follows the local flux, T ∝ F^(1/5.6), 1500 K at the melting radius. Approximate: one real scattering, the rest as a diffuse term.

**Ionisation cones.** The torus's own openings, by direction, light the galaxy's gas; photons are used up along each direction by recombination. Rays and gaps in the cone are therefore shadows of real clouds in the torus.

**Young stars.** `yso.py` uses the same curves and launch dates at 300 km/s, with line light in place of synchrotron: hydrogen in a thin skin at each front, sulphur in the cooling layer behind.

## 6. True brightness: what the eye can see

| Object | Seen by eye? | Number |
|---|---|---|
| M87-like kiloparsec jet | Yes, through a large telescope, as a blue-white thread in a warm glow | whole jet 3 mJy (PRIOR); see section 8 |
| Lobes of any radio galaxy | **No.** Their electrons lost the energy for visible light long ago; every lobe picture here is radio | break far below 10¹⁴ Hz (DERIVED) |
| Hot spots | barely, as faint points in long exposures | PRIOR |
| Plumes, tails, relics | No | as lobes |
| Foot of a jet | Yes if you were there. M87's unresolved core, 1 mJy inside ~20 microarcsec, is about −7 mag/arcsec², some 25 times dimmer than the Sun's face | DERIVED from PRIOR flux |
| Torus | Yes, close: scattered blue-white light, reddened edges, and dull red heat where dust is at 1500 K | DERIVED |
| Ionisation cones | faintly, green | PRIOR |
| Young-star jets | red, too faint for colour without a long exposure | PRIOR |
| Cluster gas, cavities | No, X-ray only | – |

## 7. What we must build

Operation counts are arithmetic, not timings. "Fetch" = one trilinear read.

| Piece | Exists (`file:line`) | Missing | Inputs, seed | Memory | Cost | Where needed | Depends on | Cheapest that looks right → better |
|---|---|---|---|---|---|---|---|---|
| Tube primitive | prim list, `volume/layout.ts:62`, `volume/prims.ts:15` | kind JET: one prim per 4–8 nodes (a bounding capsule), nodes in `vt_tables` | P_jet, age, host pressure, spin axis, seed | 100 B a node, 200–1,600 nodes a source: 20–160 kB (float32, 25 numbers; can halve) | locate ~60 ops a tube | resolved, tube radius over 1 pixel | octree nodes | 32 nodes → 200 |
| Flux-tube field | – | the ψ1, ψ2 function | seed | one tiling 64³ texture of the warped pair with derivatives, two rgba16f: 4 MB, shared by all sources | reference: 9 noise triples a sample, ~5,000 ops. Baked: 2 fetches a size, 4–6 a sample, ~150 ops | jet, lobe, hole | – | 2 sizes, baked → 3 sizes, computed |
| Synchrotron light | bands in the march | field to light, ageing table, beaming | α, B, age | 240 × 4 B | ~80 ops | same | tube | one index and colour by age → table |
| Shock list | – | up to 48 a tube, culled per prim to 1–3 | power, launch dates | 28 B each | ~25 ops each | knots, arcs, hot spots | tube | sharp edge, one-sided fade |
| Cavity and shell in hot gas | CAVITY kind, `volume/layout.ts:63` | hot gas as X-ray emission; ellipsoidal shell | P_jet, age, gas profile | 96 B | ~40 ops | cluster views, X-ray only | tube | analytic shell |
| Foot of the jet | – (hot flow is planned in compact-objects.md) | media function on the bent ray | M, ṁ, spin | none beyond the baked pair | 2–3 samples a ray step, ~200 ops each | under ~10⁴ r_g | bent rays | rim and threads → absorption in 3 bands |
| Clumpy dust and wind | dust march | the recipe as a local node field; table of optical depth from the centre | M, λ, axis, seed | 64 × 128 × 128 × 2 B = 2 MB while near | build ~1 M samples × ~1,500 ops, once; then 1 fetch a sample | 0.1–50 pc | nucleus spectrum | escape chance only → table |
| Dust heat | – | temperature from the table, Planck in 3 bands | same | 1 kB | 1 table read | same, infrared | above | – |
| Ionisation cones | AGN point and bicone of points, `subsystems/star-clusters.ts:122`; line ratios, `physics/gas/agn.ts:52`; band table written, `agn.ts:62` | march emission from real gas with a direction mask instead of splats | Q, axis | mask 128 × 256 bytes = 32 kB | 1 fetch a sample | whole galaxy | torus table | smooth cone → mask with shadows |
| Young-star flow | – | line light behind each front | age, mass, seed | 32 B a front, ~40 fronts | ~60 ops a front, 1–3 after culling | under ~1 pc | tube | hydrogen only → 3 lines and cooling layer |
| Line and point hand-over | star pass | table of light per length and view | – | 8 B a node | none per pixel | tube radius under 1 pixel | tube | see below |
| Parent's books | nucleus share, `scene/populations.ts:80` | jet power taken from the hole's own accretion entry, never from starlight | M, ṁ, spin | – | – | all | – | – |

**Bounds.** A jet can be 10⁴ times longer than wide, so one box is useless: rays would step through emptiness. Capsules of 4–8 nodes fit tightly. Our reference takes 224–353 steps on a lit pixel and up to 595 at worst, with noise computed exactly.

**Cheapest version that looks right (estimate, unmeasured).** Two thread sizes from the baked texture, 32 jittered samples a lit pixel with history, quarter-resolution rays for lobes (their threads are wide) and full resolution only inside jets. That is about 32 × 6 = 200 fetches and ~8,000 ops a marched ray, against ~1.4 million ops for the reference. A lobe over the full 3024 × 1890 screen at quarter resolution is then 1.4 M rays, or ~11 G ops and 290 M fetches a frame. That is the figure to measure first on an M3; it is likely to need the resolution scale of the rest of the march.

**Hand-over (measured on the reference, `handover.py`).** Integrate the emissivity over each node's cross-section into a light per length. Marched light against that line light: 0.97 to 1.01 while a pixel is under one tube radius, 1.14 at two radii, 1.86 at four. So **switch from march to line at one pixel per tube radius**, blending from 0.5 to 1, and from line to point when the whole line is under a pixel. The sum is the same number at each stage.

**Build order.**
1. Bake the thread texture; draw one straight tube through the octree march; check against `field.py`.
2. Node list, bends, capsules, hand-over to line and point.
3. Beaming, ageing table, shocks: jets and lobes in radio bands, jets by eye.
4. Dust recipe and centre table; retire the AGN splat cone in favour of the mask.
5. Young-star flows through the same primitive.
6. Media function on bent rays, with the hole work.
7. Cavities and shells with the X-ray band.

## 8. Measured on our own pictures (`measure.py`, all DERIVED)

| Quantity | Ours | Maps and simulations | Verdict |
|---|---|---|---|
| Thread width, powerful double | 0.74 kpc (0.37–0.86) | ~1.1 kpc in Cygnus A [31]; free threads 1.2 ± 0.5 kpc [35] | a little thin |
| Skewness of brightness after removing the smooth part | 1.7 double, 3.0 plume | 0.6–1.4 for a driven turbulent field in cluster gas, not in lobes [36] | our threads are still somewhat too strong, most in the plume |
| Power spectrum slope of brightness, 2D | −2.7 (double), −2.6 (plume) | about −11/3 for projected Kolmogorov turbulence (PRIOR); no lobe measurement found | flatter: too much fine detail |
| Spectral index 0.15–1.4 GHz, head to core | −0.74 to −1.9 | steepens toward the core | right direction; the inner end is probably too steep |
| Whole-source index, double | −0.95 | – | – |
| Equipartition field for a Cygnus A luminosity in our lobe | 64 µG | ≥ 60 µG [31]; the builder assumes 55 | agrees |
| Jet to counter-jet, plume at 52° | 8.7, 4.3, 1.9 at 2, 5, 20 projected kpc | falls outward as the jet slows [26] | right behaviour |
| Polarised share, kiloparsec jet | median 0.48, top tenth 0.64; limit 0.71 | – | plausible |
| Edge brightening, kiloparsec jet | **one edge only**: a wound field is seen side-on at one edge and end-on at the other | M87's edges are both bright and highly polarised [24] | missing; needs a field that is stronger in the sheath |
| Edge brightening, foot of the jet | the edge turning toward us is ~3 times brighter than the other | both edges bright, faint centre [23] | too lopsided |
| M87-like jet by eye | peak 14.3, brightest 1% 16.0, median 20.3 mag/arcsec² for 3 mJy in all | – | visible |
| Knot spacing | set by the shock list | – | input, not a prediction |

## 9. Target list, marked against the final pictures

| # | Shown? | Where |
|---|---|---|
| 1 threads 1–2% of the lobe width | mostly: 3% of the width | fourkinds-1 |
| 2 unequal threads | yes | fourkinds-1, -4 |
| 3 sharp head, ragged rear | yes | fourkinds-1 |
| 4 colour by age | yes | all radio sheets |
| 5 two hot spots, sharp outer side | partly: both shown, the sharp side is weak | fourkinds-1 |
| 6 thin, bent, one-sided jet | yes; knots weak in this source | fourkinds-1 |
| 7 edge-brightened foot, lane, shadow | shadow and threads yes; one bright edge, not two | base-1 to -4 |
| 8 one-sided knots, uneven | yes | m87-1, -2 |
| 9 helical threads; polarised edges | threads yes; polarisation contrast between edge and axis not shown | m87_radio |
| 10 flare and meandering plume | yes | fourkinds-2 |
| 11 merging, reddening tails | yes | fourkinds-3 |
| 12 restarted pair in a relic | yes | fourkinds-4 |
| 13 cavities, rim, shock | yes, clearest after dividing by the mean profile | xray |
| 14 torus without outline, lit faces, polar dust | yes | nucleus-1 to -6 |
| 15 patchy cones | yes | ioncone-2 |
| 16 chain of bow shocks, disc shadow | yes; the two gases differ only slightly in hue by eye, as they should | youngstar |

## 10. Reference code

`photoreal/tools/objects/jets-nuclei/`. Python with NumPy, plus **Numba** to compile the loops (`pip install numba`); Pillow for pictures.

| File | Holds |
|---|---|
| `noise.py` | gradient noise with exact derivatives; warps; flux tubes |
| `synch.py` | synchrotron, ageing, inverse Compton, equipartition: exact by quadrature |
| `field.py` | tubes, shocks, light, the march |
| `sources.py` | builders: powerful double, plume, tail, restarted, repeated, turning axis, M87-like, streaming jet |
| `base.py` | foot of the jet on bent rays |
| `nucleus.py` | dust, wind, broad-line glow, ionisation cones |
| `yso.py` | young-star flows |
| `handover.py` | light per length, and the switch from march to line |
| `measure.py`, `look.py`, `views.py` | the numbers above; display; sheets |
| `tests/` | 20 tests: `python3 -m unittest discover tests`, about 15 s |

Tests cover: the synchrotron kernel and power law against closed forms, polarised share, CMB field, ageing, the break formula, inverse Compton against the energy ratio, equipartition, noise derivatives, zero divergence, light of a plain cylinder, the beaming ratio, light kept at three zooms, the line hand-over, no jump in time, shadow size, no seam on the axis, and the scatter of columns through the torus.

## 11. Weakest points

1. **No paper was read in full**, against the brief. All outside numbers are SECONDHAND. The host names were refused by this machine's network rules.
2. The flow is not solved. Bends, shock places and strengths, and lobe outlines are recipes; they look right but predict nothing.
3. Edge brightening is one-sided (section 8). The first physical thing to improve.
4. Where a bend is tighter than the tube's radius, the nearest point is not unique and a small gash shows (left plume, `fourkinds-2`). Limit curvature in the builder.
5. No Faraday rotation, no shock-compressed particle spectra, no self-Compton light in hot spots, no gamma rays drawn. `synch.py` gives inverse Compton on the CMB only; starlight as a target is missing.
6. Neutron-star and stellar-hole jets were not drawn. The turning-axis builder exists, but its picture still looked like a rope and was left out.
7. Dust uses one scattering and an approximate temperature; the 10 µm silicate feature is left out.
8. Costs for the GPU are arithmetic. Nothing was run on a graphics card.
9. The streaks and arcs near the hole come from the same recipe as elsewhere, not from a plasma simulation.

## 12. Papers and data to ask for

Allow `arxiv.org` in the environment's network settings, then read first: [10], [11], [12], [22], [24], [26], [36], [38], [40]. Useful downloads: a slice or synthetic map from [11] or [12] for a true power spectrum of lobe brightness; VLA images of Cygnus A and Hercules A as FITS.

## 13. Sources

Seen only through a search service. arXiv numbers are as the service gave them.

[1] James and others 2015, arXiv:1502.03808 · [2] Bruneton 2020, ebruneton.github.io/black_hole_shader · [3] blackhole_renderer, docs.rs · [4] threejs forum "Gargantua" 92834 and similar write-ups · [5] svs.gsfc.nasa.gov/14217 · [6] svs.gsfc.nasa.gov/14576, /14818 · [7] yt, arXiv:1011.3514, 1112.4482 · [8] The physics of volume rendering, arXiv:1410.6022 · [9] IllustrisTNG Explorer3D, tng-project.org · [10] Hardcastle and Krause 2014, arXiv:1406.5300 · [11] PRAiSE arXiv:2202.04420, BRAiSE arXiv:2506.19541 · [12] Mukherjee and others, arXiv:2009.10475, 2105.02836 · [13] Borse and others, arXiv:2009.13540 · [14] Rossi and others 2008, arXiv:0806.1648 · [15] RAPTOR, arXiv:1801.10452 · [16] GPU ipole, arXiv:2302.02733 · [17] Schneider, Nubis talks 2015, 2017, 2023, advances.realtimerendering.com · [18] Bridson and others 2007, curl noise · [19] iquilezles-style domain warping, secondary write-ups · [20] raymarched nebula and explosion write-ups, dev.to and moonjump.com · [21] magnetic filaments in radio galaxies, arXiv:2606.27591 · [22] intracluster magnetic filaments and a jet, arXiv:2206.14319 · [23] Kim and others 2018, arXiv:1805.02478, with 1512.03783 and 1007.0426 · [24] Pasetto and others 2021, arXiv:2112.06971 · [25] Cygnus A jet, ApJ ab1b0e · [26] Laing and Bridle 2002, arXiv:astro-ph/0206215, 0207427 · [27] 3C 31, arXiv:astro-ph/0311499, MNRAS 382, 526 · [28] recollimation, thesis 30863 (Lancashire) and arXiv:1209.4637 · [29] 3C 273, arXiv:astro-ph/0605530, 0012162, 0101299 · [30] Centaurus A, arXiv:astro-ph/0111340, 0304443, 0903.2663 · [31] Carilli and Barthel 1996; filaments chapter 10.1007/978-94-009-0977-9_62; 1″ = 1.1 kpc from arXiv:2009.06554 · [32] Snios and others 2018, arXiv:1802.10106 · [33] Timmerman and others 2022, arXiv:2108.07287 · [34] Fornax A, arXiv:1911.09424 · [35] ESO 137-006, arXiv:2004.03203 · [36] fluctuation dynamo, arXiv:2108.13945 · [37] NGC 1265, arXiv:1004.3540, 2005.12298 · [38] Wada 2012, arXiv:1208.5272 · [39] Circinus, arXiv:1708.07838, 2007.13554 · [40] Hartigan and others 2011, arXiv:1104.4341 · [41] HH 111, Reipurth and others 1997 · [42] HH 211, arXiv:2409.16061

No held-out galaxy was used. NASA's jet film [5] names host galaxies, none of them held out.
