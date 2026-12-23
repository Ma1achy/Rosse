# relativity-2: fast flight and the fall into a hole, second pass (23 Dec 2026)

Follows `moving-observer.md` (the rule g = (k·u_camera)/(k·u_source), speed table, bridge metric). Code: `photoreal/tools/objects/relativity-2/`. Pictures and clips: branch `cloud/relativity-2-images`. Units G = c = M = 1; the horizon of a hole without spin is at r = 2.

Labels: **SECONDHAND** = a search tool's summary; **DERIVED** = worked out here; **TESTED** = held by a test or a measurement in our code; **PRIOR** = memory. Paper sites were blocked from this machine: **no source was read in full**, so the brief's "15 read in full" is not met. The physics rests on derivation and tests, not on citations.

## 1. Answers first

1. **The camera can go inside.** One change to the planned hole kernel does it: measure the azimuth in infalling coordinates. Nothing then divides by zero at the horizon, in 32 bits too (section 3).
2. **Straight out is never blue in a free fall from far.** It reddens at every depth, g = 1/(1+√(2/r)). Exactly sideways there is no shift at all, at any depth. The blue is a band from sideways to the edge of the dark, brightest at that edge.
3. **At the end, the outside sky becomes a thin, very bright blue-white ring round your waist,** nearly black above and below.
4. **With spin the vacuum answer fails at the inner horizon.** A patch of sky there is blue-shifted without limit. We stop just above it and say so.
5. **The first pass lost stars** wherever the sky was squeezed. Light is now kept to 3% or better (10% at r = 0.2, where the ring is thinner than a pixel of the test picture).
6. **All effects of the camera's own motion can be off**, and then the picture equals the plain camera's bit for bit.
7. **Cost estimate, not a timing:** full-screen hole about 660 to 1070 operations a pixel at the default setting; flight map 24.

## 2. Apparent turning

What a camera receives depends only on where and when it is, so there are two ways to draw a pass:

| Way | How | Used for |
|---|---|---|
| A: camera flies, thing at rest | boost the ray, trace the still thing | everything at rest in the star frame |
| B: thing flies, camera at rest | for each ray solve the moment the light left the moving, shortened surface | ships, moons, anything moving against the frame |

- They give the same struck points to 2×10⁻⁵ of a radius at 0.5, 0.9 and 0.99c (TESTED). Only the background differs: the stars rest with the thing in A, with the camera in B.
- For steady motion the delay has a closed form (a quadratic). For a circle, one closed step plus two Newton steps.
- A ball's outline stays a circle to 10⁻¹² at any speed (TESTED); its markings turn. Long straight edges bend into arcs. A passing planet shows its far side.
- **Colour is strong because the spectrum is real.** At 0.9c a giant planet's methane bands (0.89, 1.15, 1.4 µm) slide into view as blue and violet stripes across the disc. At 0.99c, seen from ahead, its own 125 K warmth glows orange. An RGB texture cannot show any of this.

## 3. The fall

### One change to the light kernel (DERIVED, TESTED)
The separated form (u = 1/r, unit direction n, cubic and quadratic forces) is already smooth at the horizon. Only the azimuth drift a(P/Δ − 1) is not. With Carter's constant K, P = r² + a² − aλ, u′ the slope along the light:

**drift = a(−1 + K u² / (1 + (a² − aλ)u² + u′))** where light falls inwards, because (P + r′)(P − r′) = ΔK.

Where light runs outwards the old form is used. The same trick gives the gas's frequency without Δ.

**Which directions are dark:** energy at infinity E ≤ 0; or, inside, 2r₊ − aλ ≤ 0; or a backward ray that comes down on the horizon.

**"Dark" means no star, not no gas.** With spin, gas dragged round just outside the horizon sends light whose energy counted from far away is negative. It still reaches a camera inside. Only light with 2r₊E − aL ≤ 0 can be dropped there. Our first cut dropped both, and part of the gas vanished at the crossing; a test now watches this.

**The camera** carries position, velocity and three axes together by parallel transport in Kerr–Schild coordinates. So the sky neither jumps nor spins by itself. Without any repair, lengths and angles hold to 3×10⁻⁵ from r = 12 to just above the inner horizon (TESTED).

**For the shader** E, λ, θ′ and r′ are *linear* in the view direction. Four rows of four numbers per frame, made on the CPU in 64 bits, replace the metric entirely.

### Where the blue is, and how bright
Angles are from straight out. "Light" is the total light received against far away. `results/ring.json`.

| Fall | r | Straight out g | Blue from–to | Largest g | Dark share of sky | Light |
|---|---|---|---|---|---|---|
| From far | 6 | 0.63 | 90–156° | 2.1 | 4% | ×2.6 |
| | 2 | 0.50 | 90–138° | 3.9 | 13% | ×9.7 |
| | 1 | 0.41 | 90–127° | 6.5 | 20% | ×32 |
| | 0.1 | 0.18 | 90–103° | 53 | 39% | ×5,600 |
| Dropped at r = 6 | 3 | 0.72 | 72–135° | 2.5 | 15% | ×4.1 |
| | 2 | 0.61 | 77–130° | 3.4 | 18% | ×7.8 |
| | 0.1 | 0.19 | 88–100° | 53 | 41% | ×5,500 |
| Circular orbit at 6, then plunge | 2 | 3.0 | one-sided | 9.8 at 22° | 31% | ×33 |
| | 1 | 1.65 | one-sided | 37 at 28° | 38% | ×430 |
| Spin 0.9, from far | 1.44 (horizon) | 0.46 | 88–139° | 9.2 | 16% | ×29 |
| | 0.70 | 0.38 | 84–128° | 65 | 24% | ×1,100 |

- Dropping from close makes the sky bluer at first: hovering there already gave ×1.22 all over. The memory fades with depth.
- Orbit then plunge is different in kind: the camera keeps its sideways speed, so the bright spot lies in its direction of travel, and "out" can be blue.
- At the inner horizon (r₋ = 0.564 for spin 0.9) light that swings round and arrives *outgoing* gains without limit: g over 850 at r₋ + 0.001. The rest of the sky stays ordinary. The totals there are dominated by a tiny spot, are only as good as the sampling, and mean "diverging".

### Where not to believe it
In a real hole the inner horizon is where in- and outgoing streams blue-shift each other and the inner mass grows hugely ("mass inflation", SECONDHAND [12], [13]). **From about there on the vacuum picture is not a prediction.** The spinning clip ends at r₋ + 0.0025. Without spin the vacuum answer is fine until tides matter, but any real hole spins a little.

### Gas
- Circles outside the innermost stable orbit; inside it a free plunge with that orbit's energy and spin momentum. That gas is still visible from inside. Recent thin-disc work also finds light from this region (SECONDHAND [14]).
- Drawn by marching emission and absorption along the exact paths. Structure is one baked tile of threads and clumps (1024 × 1536 × 9), carried and sheared by the flow in two blended phases that reset out of step, so nothing depends on history. Inside, the gas keeps the pattern it had at the edge, which the plunge stretches into streaks.
- One number, opacity, separates a fed hole (9 straight down) from a starving one (10⁻¹¹). Only the second lets the sky be seen beside it: gas at 5,600 K is 10¹¹ times brighter than the Milky Way. **The starving hole is a choice made so that both show.**
- Approximate: grey gas, temperature law r^−0.42 (gentler than a plain thin disc), off-plane gas moving like the gas below it, no light scattered from gas to gas.

### Light beyond the visible
Stored sky 0.1–1000 µm in real spectra, plus closed forms outside it: X-ray background, warm local gas, radio sky, microwave background (levels PRIOR). Between 0.0912 and 0.01 µm the Galaxy is opaque and little is known: treated as dark. Exposure follows the scene with a lag of about eight frames. Glare must include light just outside the frame, faded in gently; otherwise the picture jumps when the ring comes into view.

## 4. Faster than light

- Bubble from the bridge: above c nothing arrives from sky angles beyond arccos(−1/v): 120° at 2c, 96° at 10c. On the ship's own view this is a black cap opening straight behind at c, 18° in radius at 2c and 34° at 10c for our wall.
- **One unbroken run** (`rocket-bubble-travel`): rocket to 0.9c; own-motion effects slide off; a bubble grows from rest to 10c; its effects slide off while the ship keeps 10c, leaving the plain camera.
- **Sliding is done by drawing the real picture for a smaller speed** (β·s, or bubble speed v·s), never by blending two pictures. Every frame is therefore a true view of something, and there is no jump.

## 5. Switches and defaults

| Switch | Off means | Near a hole | Inside a hole |
|---|---|---|---|
| Master | all four off | hovering camera's directions, true colours | falling camera's directions, true colours |
| Aberration, with turning | plain directions | directions of the camera that hovers | cannot be off: nothing hovers |
| Colour | spectrum stays | sky keeps its colour | same |
| Beaming | brightness stays | sky keeps its brightness | same |
| Delay | things seen where they are now | same | same |

- **Default: off** (owner's rule; replaces `moving-observer.md` section 3). The warp bubble is off unless chosen.
- **What belongs to the object always stays:** bending, shadow, the gas's own Doppler and gravity shift as seen from far away, jets, lensing. The split is exact: g = (1/E) · (E/ν_gas); the switches act on the first factor only.
- **Blend to falling directions:** full hover above about 1.9 horizon radii, sliding to the falling frame at 1.02. Inside, "as seen from far away" has no meaning for the gas, so its reference moves to the falling camera between 1.4 and 1.0 horizon radii. This is a choice, not physics.
- All off equals the plain camera exactly, and costs nothing extra: skip the boost when β·s = 0 (TESTED bit for bit).

## 6. For the live engine

`gpu/observer.wgsl`: portable WGSL, no extensions, one storage buffer at most per map. Compiled and run in software WebGPU against the 64-bit truth (`results/gpu.json`, 4096 directions each):

| Piece | Direction error (typical, worst 1%) | g error | Operations | Memory |
|---|---|---|---|---|
| Boost, 0.1c to 1 − 10⁻⁷ | 8×10⁻⁸, 2×10⁻⁶ | 6×10⁻⁸ | 24 | 64 B |
| Slide and gain with switches | – | – | ~10 | – |
| Delay, steady / circle | – | – | ~15 / ~70 | – |
| Hole without spin, bubble: table a frame | 6–16×10⁻⁵, 2×10⁻⁴ | 10⁻⁶–10⁻⁵ | ~30 + 1 read pair | 8 kB |
| Hole with spin, 20 steps | 3×10⁻⁵, 2×10⁻⁴ to 10⁻³ deep inside | 3×10⁻⁸ | ~150 a step | 96 B |

- One pixel at 3024 across 100° is 6×10⁻⁴ rad, so typical errors are a tenth of a pixel or less. The floor of 3×10⁻⁵ comes from `sin`, `cos` and `atan2`, whose accuracy WGSL leaves loose (PRIOR).
- The no-spin table is spaced evenly in −ln(1 − angle/edge). That turns the endless winding at the edge of the dark into a straight line, so 1024 entries are enough.
- With spin no such table exists. Trace a coarse grid of rays, blend, and trace in full only where the blend would miss or the dark begins.

Full-screen hole at 3024×1890, measured in 64 bits with random pixels (`results/settings.json`), five places from r = 6 to r = 0.8:

| Setting | Grid, steps | Traced in full | Operations a pixel | Sky error, px: typical / worst 5% |
|---|---|---|---|---|
| Reference | every pixel, N = 40 | all | 4,400–7,900 | 0.003 / 0.04 or less |
| Default | 8 px, N = 20 | 8–13% | 660–1,070 | 0.07 / 0.65 or less |
| Cheap | 12 px, N = 14 | 6–10% | 410–660 | 0.24 / 2.7 or less |

**Estimates only:** 5.7 million pixels × 1,000 operations is 6×10⁹ a frame. If a laptop chip sustains 1–1.5×10¹² a second on this, the default is about 4–6 ms and the cheap one 2–4 ms. So **the 4 ms aim is likely met by "cheap", not surely by "default"**. The flight map, 24 + 10 operations, should be near 0.2 ms. Gas costs extra and is not in these numbers: the CPU version takes 5 to 15 samples per crossing of the disc, each two layers × 8–16 tile reads.

**Live test page:** `gpu/live/` builds one HTML file (`live.html` on the images branch) that flies both falls with these functions, the coarse grid, a 27-band sky and stars drawn as screen dots through the inverse map. It ran correctly in software WebGPU; opened on the real machine it reads out the graphics time.

**Star light in the engine:** two stores. Points where a cell of the direction mesh sees little sky; a star map, read along the squeezed direction (up to 16 reads), where it sees much; one weight fixed on the mesh shares them. **Blend the star map as light, never as logarithms:** log blending lost 45% of it here before a test caught it.

## 7. How others draw it, and what we take

All SECONDHAND.

| # | Source | What it does | We take |
|---|---|---|---|
| 1 | James, von Tunzelmann, Franklin, Thorne 2015 (DNGR, *Interstellar*) | ray bundles through Kerr; removed flicker; at least 30 min a frame on 10 cores (quoted by [2]) | pixel footprint chosen by the map itself |
| 2 | Bruneton 2020 | no-spin hole, disc and stars in real time from tables | a table where the metric allows |
| 3 | Verbraeck, Eisemann 2021 | adaptive grid of rays, ~1 s a grid, ~20 ms a frame | coarse grid plus full rays; ours is made every frame |
| 4 | Müller, Weiskopf 2010 | interactive sky for hovering and radial fall, with a stored file below the horizon | both cameras side by side |
| 5 | Riazuelo 2019, I and III | no-spin and Kerr fall, careful stars | points through the inverse map |
| 6 | Hamilton, Polhemus 2010; Black Hole Flight Simulator | falling views inside a charged hole; planetarium shows; no spin | one continuous fall |
| 7 | Schnittman, NASA 2024 | 360° plunge, 4.3 million suns, no spin, 5 days on a supercomputer | looking round during the fall |
| 8 | Davelaar et al. 2018 (RAPTOR) | 360° film from inside a simulated flow | camera carried by the motion |
| 9 | GRay2; Bozzola et al.; Skylight; Blacklight | horizon-regular coordinates; backward rays only creep up to the horizon | Kerr–Schild for the camera, a closed test for the dark |
| 10 | Odyssey 2016 | GPU Kerr, ~1 ns a step | scale check for our step count |
| 11 | Marck 1983 | carried frame in Kerr in closed form | ours is integrated; his is the cheaper CPU route |
| 12 | Poisson, Israel 1990 | mass inflation | where to stop |
| 13 | Hamilton and co-workers on counter-streaming | why both streams are needed | the wording above |
| 14 | Mummery, Balbus 2023; Mummery et al. 2024 | light from inside the innermost orbit | gas that glows as it plunges |
| 15 | Vlachos 2010 (water); van Wijk IBFV | two blended phases that reset while hidden | the gas flow |
| 16 | Müller, Weiskopf 2012; Clark, Hiscock, Larson 1999 | warp bubble from inside and out | the cap |
| 17 | Hornof et al. 2025 | turning photographed with a gated camera, 0.8c cube, 0.999c ball | what a pass must show |

**Common faults:** a sky painted blue straight out; RGB multiplied by a power of g; the picture stopping or cutting at the horizon; gas ending at the innermost orbit; stars smeared or lost at the ring.

## 8. What we must build

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Boost and switches | here, WGSL; ray set-up `dust-volume-march.wgsl:826` | wiring | β, five sliders | 64 B | 34/px | everywhere | table axis over g (`spectra.ts:507`) | as is |
| Hole ray through the horizon | here, WGSL; first pass `compact-objects/rays.py` | wiring | four rows a frame | 96 B | 150/step | within ~50 r | – | 12 px, N = 14 / 8 px, N = 20 |
| Carried camera | here, Python | TypeScript port, 64-bit | position, velocity, axes | bytes | ~400 a step on the CPU | near holes | nested frames | as is |
| Coarse grid and full rays | measured here | the pass and its list of cells | direction map | 380×238×16 B = 1.4 MB | above | near holes | hole ray | as is |
| Stars through a map | here, Python | GPU version | direction mesh, star list | star map 1024×512, 12–54 bands | per star image | near holes, bubbles | far-sky store | one read / up to 16 |
| Gas near the hole | here; look jobs on `cloud/compact-look-2` | one field for both | opacity, temperature, seed | tile 14 MB at 8 bits, less at 512² | per sample | within ~60 r | the engine's march | fewer samples / this |
| No-spin and bubble table | here, WGSL | per-frame bake | r, velocity; or v | 8 kB | 1024 rays a frame | – | – | as is |
| Delay for movers | here, WGSL | wiring | orbits | 0 | 15–70 | moving things | closed paths | as is |
| Exposure with lag | auto exposure exists | range 10⁸ and more, lag | – | – | – | inside | – | as is |

**Build order:** (1) boost and switches with the g axis; (2) hole ray with the four rows; (3) carried camera on the CPU; (4) coarse grid; (5) stars through the map; (6) gas; (7) bubble; (8) delay. No new pipeline, tree or renderer. A hole's ray is the only addition: the march asks it for the next segment instead of going straight.

## 9. Target list, marked on the final views

See the README on the images branch.

## 10. Weakest points

1. No source read in full.
2. No GPU timing. The 4 ms question stays open until it is run on the real machine.
3. The sky and gas are stand-ins, not the engine's own. The bright 8,785 stars are real; the rest, the clouds and the gas are made up.
4. The bright magnified ring near the hole shows few faint stars, because our list ends at magnitude 11.5.
5. Hydrogen clouds shifted by the camera give green and violet patches. That is right for line light, but their number and size are made up; the largest were dimmed towards real levels.
6. Gas light is grey and unpolarised, without scattering or magnetic structure from a simulation.
7. Glare strengths are from memory.
8. The passing star is too plain to show its turning, and the gas is grainy at its thin edge.

**Downloads to ask for:** the papers above, first [1], [2], [3], [6], [13]; a soft X-ray sky and a far-infrared sky; a deeper star list.

Links: [1](https://arxiv.org/abs/1502.03808) · [2](https://arxiv.org/abs/2010.08735) · [3](https://publications.graphics.tudelft.nl/papers/155) · [4](https://www.vis.uni-stuttgart.de/forschung/wissenschaftliche-visualisierung/relativistische-visualisierung/distortion-of-the-stellar-sky-by-a-schwarzschild-black-hole) · [5](https://arxiv.org/abs/1511.06025) · [6](https://arxiv.org/abs/1012.4043), [simulator](https://jila.colorado.edu/%7Eajsh/insidebh/bhfs.html) · [7](https://svs.gsfc.nasa.gov/14576) · [8](https://arxiv.org/abs/1811.08369) · [9](https://arxiv.org/abs/1706.07062), [b](https://arxiv.org/abs/2310.02321), [c](https://arxiv.org/abs/2206.06429), [d](https://arxiv.org/abs/2203.15963) · [10](https://arxiv.org/abs/1601.02063) · [11](https://arxiv.org/abs/2003.09506) (describes it) · [12](https://ui.adsabs.harvard.edu/abs/1990PhRvD..41.1796P/abstract) · [13](https://arxiv.org/abs/0811.1926) · [14](https://arxiv.org/abs/2302.14437), [b](https://arxiv.org/abs/2405.09175) · [15](https://www.advances.realtimerendering.com/s2010/) · [16](https://arxiv.org/abs/1107.5650), [b](https://arxiv.org/abs/gr-qc/9907019) · [17](https://arxiv.org/abs/2409.04296)
