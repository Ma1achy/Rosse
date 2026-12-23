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
8. Knots with a sharp front and a slow fade behind, unevenly spaced.
9. Helical threads in the jet; edges more polarised than the axis.
10. Slow-family flare, then a meandering plume that fades outward with no hot spot.
11. Tails that bend together, thicken and redden.
12. Restarted source: small bright pair inside a dim, red, edgeless old pair.
13. X-ray gas with cavities, a brighter rim and a shock outside.
14. Torus made of clouds with no outline; lit inner faces; polar dust glowing in the infrared.
15. Ionisation cones that light the galaxy's own gas patchily.
16. Young-star jet: chain of bow shocks, red-orange, with sulphur light behind hydrogen light, disc shadow at the root.
