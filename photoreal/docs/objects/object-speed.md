# Object speed: one march for discs, jets, remnants and nebulae (23 Dec 2026)

Code: `src/shaders/photometric/volume/object-march.wgsl` (the march), `object-bake.wgsl` (what is made before it), `object-join.wgsl` (the way into the galaxy's march); runner, checks and timing page in `tools/objects/object-speed/`. Pictures: branch `cloud/object-speed-images`.

**Labels.** SECONDHAND: seen in a search extract, page not opened · DERIVED: counted or measured by our code · PRIOR: memory. **Nothing is READ**: arXiv, NVIDIA, Guerrilla and author sites are closed to this machine. **No graphics card was here, so there is no frame time anywhere in this document.** Counts are of stored reads, places looked at and arithmetic.

## 1. Results

1. **Three stored forms cover every object**: a thin LAYER (discs), sparse BRICKS (jets, lobes, nebulae), a folded SHEET (remnants, bubbles). They share one record, one light sum, one step rule, one hand-over to a point and one way out. No noise is computed in the march.
2. **A feeding disc costs 29 stored reads and about 2,500 operations a covered pixel**, against about 26,000 operations at the cheapest before (DERIVED). One ray a pixel is enough.
3. **A jet costs 63 reads a covered pixel, and 12 to 16 when rays are matched to its cells.** Matching lost nothing we could measure (section 4).
4. **A remnant costs 40 reads and about 7,000 operations.** That is over budget when it fills the view.
5. **300 small objects at once cost 3.3 reads a pixel of the full 3024 x 1890 frame** (DERIVED).
6. **Light is the same at every size**, to 8 % at worst and mostly 3 % (section 6). The test for this found four real faults, one of which halved a small disc's light.
7. **It is not wired into the engine.** The join is written and its rule is tested, but the galaxy's march does not call it yet (section 5).

## 2. What others report

| Source | Method | Cost given | We take | Label |
|---|---|---|---|---|
| Nubis, Schneider 2015 | base shape, eroded by noise, few steps outside | under 2 ms, PS4 | big steps outside, small inside | SECONDHAND |
| Nubis Cubed 2023 | voxels, compressed distance field for skipping, stored light | not found | skip distance and light kept with the volume | SECONDHAND |
| Toft, Bowles, Zimmermann 2016 (1609.05344) | half size, jitter, reuse of the last frame | 128 steps: 297.7 ms full size, 128.0 half size; 8 steps half size 2.3 ms, 7.5 with jitter and reuse | fewer places beats everything else | SECONDHAND |
| Pharr, Wronski, Salvi, Fajardo 2024 (2407.06107) | one random read in place of a smooth filter | volumes 1.60x (linear) and 2.77x (cubic) faster | the idea behind our one-read cubic | SECONDHAND |
| Wronski and others 2025 (2504.05562) | sharing those samples between pixels | over 10 dB better when magnified | warning: noise shows when magnified | SECONDHAND |
| Deakin, Knackstedt 2019, 2020 | Chebyshev distance map over blocks | GTX 1080, times not found | the skip distance in our index | SECONDHAND |
| NanoVDB, Museth 2021; GVDB 2016 | sparse tree, stepping through empty nodes | times not found | bricks, but one flat index | SECONDHAND |
| GPU volumes with VDB 2025 (2504.04564) | survey remark | gains shrink with soft transfer functions | skipping alone is not enough | SECONDHAND |
| GigaVoxels, Crassin 2009 | bricks in an octree, level by distance | - | level by pixel; ours also by smoothness | SECONDHAND |
| Unreal heterogeneous volumes | step factor and light-cache factor | 20 fps for one data set, RTX 3500 Ada laptop | exposes the same two settings | SECONDHAND |
| Engel, Kraus, Ertl 2001 | integrate between two samples in closed form | fewer steps | our disc and shell pieces are closed forms | SECONDHAND |
| Kulla, Fajardo 2012 | equal angles round a light | - | not needed: light is stored | SECONDHAND |
| Deep opacity maps 2008, Fourier opacity 2010 | shadow in few layers | times not found | not needed: light is stored | SECONDHAND |
| Vlachos 2010, flow maps | two copies out of step | two reads | the stored disc flow does this per ring | SECONDHAND |
| Bruneton 2020, black holes | tables, no spin | 150 fps at 1080p, GTX 960 (from `lensing-system.md`) | - | SECONDHAND |
| Hierarchical depth impostors 2005; octahedral impostors 2018 | picture of a cloud, reused | - | not used: a moving disc would have to be redrawn anyway | SECONDHAND |

**Reuse of the last frame.** None of our counts depend on it. A turning disc shears, so its history smears; the engine's own accumulation can still remove the last grain.

## 3. The budget

DERIVED from an assumed card: 4 x 10^12 operations a second (brief), 107 x 10^9 filtered reads a second (SECONDHAND data sheet), 8 ms, 5.72 million pixels.

| | At the peak rate | At 40 % of it (used here, PRIOR) |
|---|---|---|
| Operations a pixel | 5,600 | 2,240 |
| Reads a pixel | 150 | 60 |

Counts a covered pixel (reads / operations, DERIVED by `count.py` and `ops.py`; operations good to 30 %). Before: the owner's own figures.

| Object | Point | 30 px across | 300 px | Fills the view | Before | Verdict |
|---|---|---|---|---|---|---|
| Feeding disc | 0 reads, one Gaussian | 238 / 21,000 on some 600 pixels | 28 / 2,500 | 29 / 2,500 | 26,000 operations at the cheapest | reads fit; operations a tenth over, and a disc rarely covers every pixel |
| Disc lit from the centre | same | same way | - | 42 / 2,900 | 40 noise octaves a place | operations a third over |
| Disc beside a black hole | - | - | - | 73 / 6,800, of it 2,200 for bending | 15 places in gas x 9 rays | 3 times over in operations |
| Jet, one ray a pixel | 0 | 83 | 51 / 5,000 | 63 / 6,000 | 8 cubic reads a step on a dense volume | over |
| Jet, rays matched to cells | 0 | - | - | 12 to 16 / 1,500 | - | fits |
| Remnant | 0 | 14 | 20 / 5,500 | 40 / 7,000 | 35 to 57 reads mean, 186 most (`variety`) | 3 times over in operations |

Three settings: **reference** (`step` 0.5), **default** (1), **cheap** (1.5, stops at 1 % left). Reads for a disc 44, 29, 23; a jet about 120, 63, 44; a remnant 64, 40, 36.

**Plan for what is over.** Beside a hole: replace the 25 small legs by the 4 to 6 large steps of `lensing-system`, and keep the light path while the camera rests. Remnant: neighbouring pieces work out the same error function twice; share it, and use a ray for 2 x 2 pixels where the map is coarse and no fold is near. Neither is built.

## 4. How each form works, and what its error is

**LAYER.** The original spends its time on 16 map reads and a noise a place, and on small steps. Now the flow at the present moment is laid out once a frame as two polar maps (density and heat, 512 x 1024 x 4 bytes each with coarser levels), and the disc's fixed shape once per object. A ray then:
1. meets the cone of the disc's steepest height in closed form, reads the shape once or twice to find the real top, and starts where the gas above holds 0.05 of optical depth. That thin part is added in closed form;
2. steps by optical depth (0.3 near the surface, more as light runs out) for a density that grows exponentially, never by more than half a layer height;
3. joins two places by a piece whose opacity is an exponential and whose source is linear in optical depth.

Time is kept per ring in double precision on the processor, so any moment works. A third, finer size of eddies is read straight from the stored loop, only when close.

**BRICKS.** Volumes are cut into 8^3 bricks with a border.
- Every place is kept at the **coarsest level that is still right** (3 % of the picture's bright level, 0.015 of optical depth), so dust between knots costs one step where the grid had four or eight. An empty brick holds its distance to the nearest full one.
- One read replaces the eight of a smooth cubic. All rays take their places on spheres round the eye, and each sphere shifts the volume by its own small offset whose spread turns the linear read into a cubic one on average. Neighbouring pixels agree, so there is no grain. In thin places faint lines show at 30 times the contrast.
- Light scattered from the star is stored times distance squared at the finest level. The peak round the star is a small Gaussian in the record.
- **Rays matched to cells**: when a cell covers several pixels, fewer rays and a cubic enlargement lose nothing. At one lobe of the jet (a cell is 5 pixels): 110, 28 and 12 reads a pixel for a ray per 1, 2 x 2 and 3 x 3 pixels, with the same median error against the original, 4.5 %.

**SHEET.** The method of `cloud/variety`, with longer steps far from the front, from the rate of the last piece, and a cubic read only near it.

| Against the owner's renderer, default | Whole light | Median a pixel | 90 % of pixels under | Exact or approximate |
|---|---|---|---|---|
| Disc | 0.95 | 6 % | 29 % | approximate; half-size flow map |
| Disc lit from the centre | 0.90 | 7 % | 46 % | approximate |
| Disc beside a hole | 0.99 | 12 % | 45 % | path exact, sums approximate |
| Jet, whole / one lobe | 0.99 / 1.00 | 5 % / 4 % | 17 % / 13 % | approximate |
| Remnant (small even steps) | 0.99 | 1.3 % | 6 % | approximate |

The disc and hole medians use the full flow map; the pictures and the whole light in the table use the half-size one. The originals carry grain of their own, which is in these numbers.

**Turning.** Over 12 frames, each 1/600 of an orbit at the rim, the uneven part of the change from frame to frame is 7.4 % a pixel at the default and 6.1 % at very fine steps; the disc's whole light varies by 0.23 % in both. So coarse steps add a little shimmer, about 4 %.

## 5. Joining the engine

The galaxy's march already uses 15 to 16 sampled textures, the most WebGPU promises. So these maps cannot be bound there. Instead:

1. Objects stay **primitives in the one octree**: its walk says which are in view, as now for clusters and shells. No second tree.
2. One compute pass, before the march, runs `om_object` for tiles of 16 x 16 that hold an object. An empty screen costs nothing. Out: light and depth, and what still shows behind.
3. In the march, `om_join` takes that as one event at its depth: dust in front dims it, it hides what lies behind. Cutting the ray anywhere gives the same light (`JoinT`).
4. Remnants' atlas moves out of the march into this pass, which frees the texture the result needs.
5. Light paths: a disc is marched along legs (place and direction at both ends). Any path from the lensing system can feed them; the simple non-spinning one here is a stand-in.

**To wire it:** `VT_PRIM_OBJECT` beside `VT_PRIM_CLUSTER` in `vt-sample.wgsl`; the call in `dust-volume-march.wgsl` where `m_glow` is called for a step (three places); the pass in the frame graph; records from the placement code. Limits: an object thicker than a step of the galaxy (a radio lobe across half a galaxy) needs two or three events, not one.

## 6. From full view to a point

| Radius on screen | Disc | Jet | Remnant |
|---|---|---|---|
| 200 px | 1.02 | 0.99 | 0.99 |
| 50 | 1.02 | 1.01 | 1.00 |
| 25 | 1.02 | 0.95 | 1.02 |
| 12 | 1.02 | 1.05 | 1.03 |
| 6 | 1.00 | 1.03 | 1.05 |
| 4 | 0.99 | 1.01 | 0.97 |
| 3 and less | 1.00 | 1.00 | 1.00 |

Green light over the total (DERIVED, `same_light.py`). The total is **measured by the march itself** from the direction the object is seen, so it follows tilt, dust and flares. Between 6 and 3 pixels the picture fades into a Gaussian of that light; below that the point pass can take it.

Faults this test found, all fixed: one ray a pixel missed a small disc's hot centre (light fell to 0.43); a ray through a shell's exact centre was up to 127 times too bright; packing light as square roots lost 8 %; wide cells mixed a star with the dust that hides it and showed a third too much, so scattered light now has a measured gain per level.

## 7. What we must build

| Piece | Have | Missing | Memory | Cost | At | Needs | Cheapest → better |
|---|---|---|---|---|---|---|---|
| Object pass and join | shaders, runner | frame graph, records from the tree | 2 targets | section 3 | all | engine | one event → several |
| Measured totals and gains | in Python, read back | on the card, a few objects a frame | 32 bytes an object | about 1,000 rays an object | small sizes | pass | on appearing → on every turn of 5 degrees |
| Feeding disc | LAYER | stream, splash, wind, companion, magnetic curtain | 5.6 MB maps a disc in view, loop 0.8 MB shared | done | > 6 px | pass | four tubes in closed form → bricks |
| Kerr light paths | legs of a non-spinning mass | the lensing system's large steps | - | 2,650 operations a ray | near | `lensing-system` | - |
| Young stars' jets | BRICKS from a solved volume | packing on the card or in a worker; motion between two states | 14 MB atlas each | done | > 6 px | pass | one state → two |
| Radio lobes, tails, nuclei | - | their volumes through `pack.py`, colour by age | 5 to 15 MB each | as the jet | - | `jets-2` | - |
| Remnants, bubbles | SHEET | fine wrinkles from the stirring tile; clouds inside pulsar nebulae | 3 MB at 512 | over | > 6 px | pass | - |
| Pulsar wind | - | torus, sheet and jets in BRICKS; threads as coarse levels | about 10 MB | est. 40 reads against 130 steps x 25 noises | > 20 px | `compact-look-2` | - |
| Planetary nebulae, pillars | own code on their branches | same BRICKS index | 1 to 5 MB | 8 to 120 reads now | > 6 px | owners | - |
| Planet-forming discs | - | LAYER with scattered light and a mid-plane in shadow | 3 MB | est. as the lit disc | - | `planet-discs-2` | - |
| Star coronas | - | field boxes in BRICKS | 5 MB | est. 60 reads at a ray for 2 x 2 | > 300 px | `stars-look` | - |

**Build order:** pass and join; totals on the card; remnants moved over; disc with stream; light paths from the lensing system; jets; then pulsar wind, planet-forming discs, coronas.

## 8. Weakest points

1. **No time was measured.** Run `node tools/objects/object-speed/timing.mjs` on a real card and paste back the last box. The 40 % in section 3 is a guess.
2. Only the three proof objects run. "The rest" in section 7 is a plan.
3. The lit disc is 10 % too dark at the default, 4 % at fine steps with the full flow map.
4. Remnants and the view beside a hole are about three times over in operations.
5. The jet's 14 MB is for one jet. Ten different ones in view would need shared shapes or smaller grids.
6. Small discs cost up to 1,150 reads a pixel at 5 pixels across the radius. It is few pixels, but a thousand such discs would add up.
7. The disc's first two sizes of eddies come from the half-size loop; torn blobs at the rim are fewer and softer than in the original, and faint steps show at the rim of the lit disc.
8. Difference pictures at 30 times are mostly saturated for discs: single eddies differ by several per cent.

**Settings to open next time:** arxiv.org, research.nvidia.com, advances.realtimerendering.com, ebruneton.github.io.
