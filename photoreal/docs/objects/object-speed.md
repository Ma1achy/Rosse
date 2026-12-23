# Object speed: one march for discs, jets, remnants and nebulae (23 Dec 2026)

Code in `src/shaders/photometric/volume/`: `object-march.wgsl` (the march), `object-bake.wgsl` (a disc's flow maps), `object-few.wgsl`, `object-fill.wgsl` and `object-turn.wgsl` (fewer rays), `object-orbit.wgsl` (light paths round a hole), `object-small*.wgsl` (small objects as cards), `object-join.wgsl` (the way into the galaxy's march). Runner, checks and timing page: `tools/objects/object-speed/`. Pictures: branch `cloud/object-speed-2-images`; the first round's are on `cloud/object-speed-images`.

**Labels.** SECONDHAND: seen in a search extract, page not opened · DERIVED: counted or measured by our code · TIMED: on the owner's machine · PRIOR: memory. **Nothing is READ.** The times in section 3 are of the version before this one. **Nothing written since has been timed**: there is no graphics card here.

## 1. Results

1. **The old march was timed: a disc that fills the view takes 14.5 ms, a jet 15.9, a remnant 15.5, the view beside a black hole 35.7 + 1.8.** The target is 4, 8 at most. The estimates had been about half the true time, and had called the disc nearly affordable (section 3).
2. **One ray now serves 8 pixels by default** (4 at `quality`, 16 at `cheap`). Pixels of a block take turns, and the last frame is fetched from where the gas was then. A view at rest becomes *exactly* the picture of one ray a pixel. In motion it keeps 81 to 104 % of the finest detail, where a plain picture of as many rays keeps 41 to 53 %. Its error is lower than the plain one except for the jet (both under 1 %) and the hole with a fast camera (equal).
3. **Round a black hole the light path is one read of a table.** Heights over the disc are crossed in closed form, because a path without spin is a plane curve. The 25 small legs a ray are gone, and the light matches the original to 1 %.
4. **Leaping was already done.** Only 4 reads a ray of a jet fall in empty bricks. What helped was longer steps in *faint* bricks: a fifth fewer reads at the same error.
5. **300 small objects are one draw of 300 cards**, each showing a portrait made by the march from the direction it is seen. Together they hold 99.5 % of the marched light.
6. **The lit disc's darkness had two causes**, both cured: a halved flow loop, and steps that put an eddy's edge too far out. 0.90 of the original's light became 0.94; the finest steps give 0.97.
7. **It is still not wired into the engine** (section 9).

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

## 3. What it costs: timed, and where the estimates were wrong

**TIMED**, version of `cloud/object-speed`: Apple M3, 3024 x 1890, one ray a pixel, GPU timestamps, 8 frames, another program sharing the card. Milliseconds.

| Object | Reference | Default | Cheap | Estimated verdict then | What was true |
|---|---|---|---|---|---|
| Feeding disc, fills the view | 17.1 | 14.5 | 13.8 | "reads fit; operations a tenth over" | 2 times over 8 ms, nearly 4 times over 4 ms |
| at 300 px | 0.41 | 0.29 | 0.34 | - | fits |
| at 30 px | 0.90 | 0.68 | 0.40 | 238 reads "on some 600 pixels" | dearer than ten times the size |
| Jet, fills the view | 26.1 | 15.9 | 12.5 | "over" | right |
| at 300 px | 1.02 | 0.84 | 0.52 | - | near the limit |
| Remnant, fills the view | 18.9 | 15.5 | 9.2 | "3 times over in operations" | right in kind, 2 times over 8 ms |
| at 300 px | 0.27 | 0.19 | 0.16 | - | fits |
| Disc round a black hole, near | 50.5 | 35.7 | 29.9 | "3 times over in operations" | 4 to 5 times over |
| its flow map | 1.8 | 1.8 | 1.8 | "done", not counted | nearly half of a 4 ms budget |
| 300 small ones together | 10.4 | 7.6 | 5.6 | "3.3 reads a pixel", taken as cheap | 7 times over 1 ms |

**Where the estimates failed** (DERIVED from these times and our counts):

1. **I assumed 40 % of the card's peak rate.** Pixels covered in the timed view, counted afterwards: disc 5.3 million (its gas shows in 2.8), jet 2.2, remnant 5.5, hole 5.7.

   | | Operations a pixel, old count | Rate reached, of 4 x 10^12 a second | Time that 40 % would give | Timed |
   |---|---|---|---|---|
   | Disc | 2,500 | 23 % | 8.3 ms | 14.5 |
   | Jet | 6,000 | 20 % | 8.0 | 15.9 |
   | Remnant | 7,000 | 62 % | 24.1 | 15.5 |
   | Hole | 6,800 | 27 % | 24.3 | 35.7 |

   So plan discs, jets and holes at **a fifth to a quarter of the peak**, not 40 %. The remnant does better: its rays all do the same few things. (Another program shared the card, so the true rates are a little higher.)
2. **Steps are not what a disc's ray costs.** Reads fall by half from reference to cheap (44 to 23), the time by a fifth. A straight line through the three points leaves about 10 of the 14.5 ms that do not depend on the steps at all. So only fewer rays could help, not a better step rule. What those 10 ms are is not known; the new page's setting `one` against `before` shows how much of it was the 183 MB result buffer.
3. **I averaged small objects over the whole frame.** Reads a pixel of the *frame* looked tiny. Per covered pixel, 300 small ones cost 80 ns, some 30 times a large disc's, because a small disc sent up to 49 rays a pixel.
4. **The flow map was left out of the sum.**

**Counts now** (DERIVED by `count.py` and `ops.py`; operations good to 30 %):

| Object, one ray | Reads a covered ray: reference / default / cheap | before |
|---|---|---|
| Feeding disc, fills the view | 62 / 35 / 22 | 44 / 29 / 23 |
| Jet, fills the view | 108 / 60 / 42 | 131 / 69 / 48 |
| Remnant, fills the view | 64 / 40 / 36 | 64 / 40 / 36 |
| Disc round a black hole | 145 / 87 / 67 | - / 73 / - |

A disc's and a hole's rays cost *more* reads than before: that is the price of the right light at eddy edges and rims, and the path's own read. A place in a disc is some 400 operations, an empty one 120; in a jet 260 and 55; in a remnant 320, and 300 for a piece between two.

Three settings for the march, times how many pixels a ray serves:

| Setting | Pixels a ray | `step` | `cut` | For |
|---|---|---|---|---|
| `quality` | 4 | 0.7 | 0.004 | stills, discs lit from the centre |
| `default` | 8 | 1 | 0.004 | everything |
| `cheap` | 16 | 1.5 | 0.01 | other things on screen |

If time followed rays alone, the default would take the old times to about 1.8 ms (disc), 2.0 (jet), 1.9 (remnant) and 4.5 (hole), **plus the fill, whose time is not known**: 202 operations and about 13 reads on every covered pixel. These are sums, not times.

## 4. How each form works, and what its error is

**LAYER.** The original spends its time on 16 map reads and a noise a place, and on small steps. Now the flow at the present moment is laid out as two polar maps, each made every fourth frame (density and heat, 512 x 1024 x 4 bytes each with coarser levels), and the disc's fixed shape once per object. A ray then:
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
| Disc | 0.97 | 5 % | 18 % | approximate |
| Disc lit from the centre | 0.94 | 5 % | 25 % | approximate (section 10) |
| Disc beside a hole | 1.01 | 10 % | 38 % | path exact to the table's grid, sums approximate |
| Jet, whole / one lobe | 0.99 / 1.00 | 5 % / 4 % | 17 % / 13 % | approximate |
| Remnant (small even steps) | 0.99 | 1.3 % | 6 % | approximate |

All three with the whole flow loop, one ray for 2 x 2 pixels against the original averaged the same way. The originals carry grain of their own, which is in these numbers.

**Turning** (version before). Over 12 frames, each 1/600 of an orbit at the rim, the uneven part of the change from frame to frame is 7.4 % a pixel at the default and 6.1 % at very fine steps; the disc's whole light varies by 0.23 % in both. So coarse steps add a little shimmer, about 4 %.

## 5. Fewer rays

**How.** (1) `rays`: one ray for each block of 2 x 2, 4 x 2 or 4 x 4 pixels, through the pixel whose turn it is; odd rows are shifted by half a block, so one frame's rays lie evenly. (2) `moved`: one place a block, how far this gas has come since the last frame. (3) `fill`: each pixel looks at its four nearest rays. A pixel hit by a ray takes that ray. Any other takes the last frame's value from where its gas was, held within half a range of what the four rays saw. Where there is no last frame, the four rays are mixed by distance, and those that disagree with the nearest count less.

**Motion is the object's own.** Discs: each ring at its orbital speed. High gas shows the pattern of rings further in, about a sixth faster; leaving that out was seen as ghosting (0.39 against 0.09 now). Shells grow. What can be looked through has no single motion: the old picture is trusted less by how many pixels front and back part in a frame. Round a hole the way back is looked up in the last frame's own map of places, since rays bend; edges and the thin ring are kept still, because they do stand still; and carried light is corrected for the gas turning towards or away from us, with a shift that is exact for circular orbits.

**Error against rays**, 800 x 450, after 13 frames, against one ray a pixel at the same moment (DERIVED, `few.py`, picture `curves.png`). *Error*: rms, as a share of the bright level after a film curve. *Detail*: strength of the finest detail over the truth's; above 1 is grain. *Crawl*: change from frame to frame that the truth does not have. *Ghost*: how much of the error looks like an older frame. "Turning": a rim orbit in 20 s; round the hole one turn at 8 GM/c2 in 4 s. "Slow" and "fast": camera going round at 6 and 60 degrees a second as well.

| View | Error, reuse: 4 / 8 / 16 pixels a ray | one frame only: 4 / 8 / 16 | plain: 4 / 8 / 16 | Detail at 8: reuse / plain | Crawl at 8: reuse / plain | Ghost at 8 |
|---|---|---|---|---|---|---|
| Black hole, turning | 0.022 / 0.029 / 0.039 | 0.025 / 0.032 / 0.040 | 0.026 / 0.032 / 0.039 | 1.00 / 0.53 | 0.028 / 0.016 | -0.05 |
| Black hole, slow | 0.022 / 0.028 / 0.039 | 0.025 / 0.032 / 0.040 | 0.026 / 0.032 / 0.039 | 0.98 / 0.53 | 0.027 / 0.015 | -0.04 |
| Black hole, fast | 0.024 / 0.032 / 0.041 | 0.026 / 0.032 / 0.040 | 0.027 / 0.032 / 0.039 | 1.04 / 0.53 | 0.030 / 0.012 | 0.10 |
| Lit disc, turning | 0.023 / 0.028 / 0.034 | 0.026 / 0.032 / 0.039 | 0.025 / 0.029 / 0.037 | 0.81 / 0.41 | 0.027 / 0.022 | 0.05 |
| Lit disc, fast | 0.022 / 0.028 / 0.034 | 0.026 / 0.032 / 0.038 | 0.024 / 0.029 / 0.036 | 0.82 / 0.42 | 0.029 / 0.026 | 0.22 |
| Disc, turning | 0.017 / 0.024 / 0.033 | 0.030 / 0.036 / 0.047 | 0.027 / 0.034 / 0.044 | 0.82 / 0.44 | 0.018 / 0.015 | 0.08 |
| Disc, slow | 0.016 / 0.023 / 0.032 | 0.030 / 0.036 / 0.048 | 0.028 / 0.034 / 0.043 | 0.84 / 0.44 | 0.017 / 0.014 | 0.12 |
| Disc, fast | 0.018 / 0.024 / 0.032 | 0.030 / 0.035 / 0.048 | 0.027 / 0.034 / 0.043 | 0.84 / 0.45 | 0.021 / 0.020 | 0.28 |
| Jet, slow | 0.002 / 0.004 / 0.005 | 0.004 / 0.006 / 0.009 | 0.002 / 0.004 / 0.013 | 1.10 / 0.88 | 0.003 / 0.001 | 0.33 |
| Jet, fast | 0.004 / 0.006 / 0.008 | 0.004 / 0.006 / 0.009 | 0.002 / 0.004 / 0.013 | 1.74 / 0.88 | 0.008 / 0.002 | 0.04 |
| Remnant, slow | 0.021 / 0.034 / 0.052 | 0.043 / 0.059 / 0.074 | 0.057 / 0.078 / 0.107 | 0.81 / 0.41 | 0.022 / 0.011 | -0.04 |
| Remnant, fast | 0.039 / 0.055 / 0.069 | 0.045 / 0.061 / 0.077 | 0.060 / 0.082 / 0.112 | 0.85 / 0.42 | 0.073 / 0.069 | 0.03 |

**At rest** all three block sizes end at the full picture, to the last bit of the half floats (tested). The first frame alone has the right light to 6 %.

**What the numbers do not show.** Looked at frame by frame and as clips (`turning_*.webp`): the disc and the jet at the default pass for the full picture. Beside the hole some grain stays along the inner edge. The remnant is softer while the camera swings fast; once it rests, every pixel has had its own ray within 8 frames.

At full size (`few_*.png`) the remnant's thin bright limb shows a slight beading at 8 pixels a ray; use `quality` there.

Plain low resolution crawls *less*, because a blurred picture has nothing fine that could. Reuse beats one frame alone except for the hole with a fast camera, where they are equal.

**Tried and dropped.** A tight limit on old values (softens a still view); letting the limit go altogether (grain round the hole); slopes from one side at an edge of the lensed disc (error 0.037 against 0.029); plain Catmull-Rom (a tenth less detail than the crisper cubic used).

**The flow maps** are now made every fourth frame, the two pages in turn; between, the march turns the old map ring by ring. Error 0.002: not visible. A quarter of the 1.8 ms.

## 6. The view beside a black hole

**Split by counting**, default, a covered ray (DERIVED). Before: 73 reads and about 6,800 operations, of it 2,200 for some 25 legs of the path and the rest for 14 places in the gas. Now:

| Part | Reads | Operations |
|---|---|---|
| Finding the path (once a ray) | 2 | about 120 |
| Place on the path (16.6 a ray) | 17 | about 600 |
| Gas (16.2 places) | 68 | about 6,500 |

So the path was a third of the work and is now a tenth. The gas is the rest, and only fewer rays or longer steps cut that.

**Why a table is enough.** Without spin a path lies in a plane through the hole. Its height angle is therefore a pure sine of the angle swept round the hole: every height is crossed where an arcsine says. The radius depends only on that swept angle, on the angle between the pixel and the hole, and on the camera's distance. So for one camera distance there is one table (512 x 512, 2 MB, half floats): one row a viewing angle, crowded towards the path that winds for ever. It is made on the card, and only when the distance changes. Rays that go round more than once cost nothing extra: up to six crossings.

Checked: the shadow's edge and the far side's inner edge fall where a separate integration puts them (`PathT`). Whole light 1.01 of the original's, median 10 % a pixel (12 % before).

Bending is used only while the hole's shadow covers at least a third of a pixel. Further off, a disc round a hole is an ordinary disc (the table would be far too coarse there: it was tried by accident, and reuse of the lit disc suffered).

**What spin needs.** The path leaves its plane, so two numbers a ray (angular momentum about the axis, Carter's constant) take the place of one, and the table gets a dimension: radius and azimuth against height angle for each pair, some 64 x 64 x 256 for one spin and distance, 8 MB at two half floats. Radius and height angle still separate, so height stays a closed form (an elliptic sine instead of a sine) once the number of turns is known. What is lost: one table serves only one spin. The alternative is no table at all but a map at the rays' size, one path for 8 x 8 pixels, joined smoothly, with single rays only near the shadow's edge; that costs about 90 paths where there were 6,000, and suits `lensing-system`. I would try the map first. Neither is built.

## 7. Leaping, and stopping

Counted a covered ray at step 1 (DERIVED):

| | All reads | Empty bricks | Full places | of them too faint to see |
|---|---|---|---|---|
| Jet, whole | 55 | 4.1 | 20.8 | 3.3 |
| Jet, one lobe | 116 | 4.4 | 53.1 | 15.9 |

| | Places | Pieces between them | Pieces that hold light |
|---|---|---|---|
| Remnant | 14.5 | 12.5 | 2.9 |

- **Jet.** Empty space costs almost nothing: the stored distance already leaps it. A brick whose brightest cell, filling all of it, would add under a tenth of a visible step now takes steps twice as long: one lobe 116 to 92 reads, median error 4.3 % to 4.4 %. Stopping early hardly ever happens, since most of a jet can be seen through.
- **Remnant.** Ten of twelve pieces are the walk up to the front. Bolder walks were tried: 18 % fewer places for a median error of 4.3 % in place of 3.6 %, and no fewer reads, because places near the front read four times. Not taken. A map of least and greatest radius a direction could halve the walk; with a ray for 8 pixels it is no longer the first thing to do.

## 8. Small objects

Under about 20 pixels in radius an object leaves the march and becomes a **card**: a square that shows a portrait of 64 x 64, made by the same march from the direction it is seen, light and what shows from behind. All cards are one instanced draw, far ones first. An object hidden by a large one is dimmed by it.
- **No pop at the hand-over**, since the picture is made from the same direction by the same code. At 20 pixels: light 1.00 (disc), 1.07 (jet), 1.02 (remnant) of a picture with 25 rays a pixel; marching with one ray gives 0.97, 1.05, 1.02.
- A new portrait is made when the view has turned by 4 degrees, or a disc's is a second old. The two then fade into each other over a quarter of a second. At most `budget` (2) a frame; a crowd that appears at once takes more, or shows as Gaussians until its turn.
- From 6 to 3 pixels the card fades into a Gaussian that holds the portrait's own light, read from its coarsest level. So nothing is measured or read back. Light at 24, 5, 3 and 1 pixels agrees to 5 % (`SmallT`).
- Memory: 400 portraits, 17 MB with coarser levels. A card costs 4 reads a pixel, 8 while it fades.
- Few fixed views for each *kind* would save the portraits, but 20 degrees between views moves a jet's knot by 7 pixels: it would show twice. Rejected.

| Radius | Disc: light / difference | Jet | Remnant | Marched, one ray: disc, jet, remnant |
|---|---|---|---|---|
| 20 px | 1.00 / 0.04 | 1.07 / 0.39 | 1.02 / 0.22 | 0.07, 0.20, 0.24 |
| 14 | 1.01 / 0.03 | 0.97 / 0.33 | 1.02 / 0.17 | 0.05, 0.30, 0.30 |
| 9 | 1.05 / 0.07 | 0.98 / 0.22 | 1.02 / 0.09 | 0.00, 0.24, 0.27 |
| 6 | 1.04 / 0.14 | 1.04 / 0.16 | 1.01 / 0.15 | 0.03, 0.16, 0.24 |

Difference: rms over the picture's own rms, against 25 rays a pixel. A small disc's march sends many rays a pixel, which is why it is near 0 and why it was dear. The jet's difference is its star, one pixel wide.

## 9. Joining the engine

The galaxy's march already uses 15 to 16 sampled textures, the most WebGPU promises. So these maps cannot be bound there. Instead:

1. Objects stay **primitives in the one octree**: its walk says which are in view, as now for clusters and shells. No second tree.
2. One compute pass, before the march, runs `om_object` for tiles of 16 x 16 that hold an object. An empty screen costs nothing. Out: light and depth, and what still shows behind.
3. In the march, `om_join` takes that as one event at its depth: dust in front dims it, it hides what lies behind. Cutting the ray anywhere gives the same light (`JoinT`).
4. Remnants' atlas moves out of the march into this pass, which frees the texture the result needs.
5. Light paths: a disc is marched along legs (place and direction at both ends). Any path from the lensing system can feed them; the simple non-spinning one here is a stand-in.

**To wire it:** `VT_PRIM_OBJECT` beside `VT_PRIM_CLUSTER` in `vt-sample.wgsl`; the call in `dust-volume-march.wgsl` where `m_glow` is called for a step (three places); the pass in the frame graph; records from the placement code. Limits: an object thicker than a step of the galaxy (a radio lobe across half a galaxy) needs two or three events, not one.

## 10. The lit disc's fault

| Lit disc against the original | Light | Median a pixel | 90 % under |
|---|---|---|---|
| Before: half-size flow loop, default step | 0.903 | 13 % | 50 % |
| Whole loop only | 0.924 | 6.7 % | 34 % |
| Now, default step | 0.943 | 5.1 % | 25 % |
| Now, `step` 0.15 | 0.971 | 2.6 % | 11 % |

1. **The stored flow had been halved** in all three directions to save 5.7 MB. That moved every eddy and flattened its slopes, and slopes are what catches the centre's light. The whole loop (6.6 MB, one for all discs) is back.
2. **A step from thin gas into a dense eddy** laid the eddy's edge too far out and too dark. Such a step is now taken again, half as long.
3. **The torn rim** was cut off at 1.2 rim radii, though blobs reach 1.3, and was searched with steps four times its thickness. The blobs are back.
4. How fast gas thickens along a ray left out the disc's flare; and grazing rays stepped up to 16 heights sideways.

The last 3 % between our own finest steps and the original, and 2.6 % between fine and default steps, remain. The plain disc went from 0.945 to 0.972, its median from 17 % to 5 %.

## 11. What we must build

| Piece | Have | Missing | Memory | Cost | At | Needs | Cheapest → better |
|---|---|---|---|---|---|---|---|
| Object pass and join | shaders, runner | frame graph, records from the tree | 2 targets | section 3 | all | engine | one event → several |
| Measured totals and gains | in Python, read back | on the card, a few objects a frame | 32 bytes an object | about 1,000 rays an object | small sizes | pass | on appearing → on every turn of 5 degrees |
| Feeding disc | LAYER | stream, splash, wind, companion, magnetic curtain | 5.6 MB maps a disc in view, loop 6.6 MB shared | done | > 6 px | pass | four tubes in closed form → bricks |
| Light paths with spin | table without spin, 2 MB | a map of paths at the rays' size, or a larger table (section 6) | 8 MB a spin as a table | about 90 paths a frame as a map | near | `lensing-system` | map → table |
| Fewer rays | built | the engine's own cut signal; one table of paths a hole in view | 16 bytes a pixel, 40 a ray | section 3 | > 20 px | pass | - |
| Small objects | built | sorting with the engine's points; portraits for hundreds of *different* objects need their maps in memory once | 17 MB | section 8 | < 20 px | pass | - |
| Young stars' jets | BRICKS from a solved volume | packing on the card or in a worker; motion between two states | 14 MB atlas each | done | > 6 px | pass | one state → two |
| Radio lobes, tails, nuclei | - | their volumes through `pack.py`, colour by age | 5 to 15 MB each | as the jet | - | `jets-2` | - |
| Remnants, bubbles | SHEET | fine wrinkles from the stirring tile; clouds inside pulsar nebulae | 3 MB at 512 | section 3 | > 6 px | pass | - |
| Pulsar wind | - | torus, sheet and jets in BRICKS; threads as coarse levels | about 10 MB | est. 40 reads against 130 steps x 25 noises | > 20 px | `compact-look-2` | - |
| Planetary nebulae, pillars | own code on their branches | same BRICKS index | 1 to 5 MB | 8 to 120 reads now | > 6 px | owners | - |
| Planet-forming discs | - | LAYER with scattered light and a mid-plane in shadow | 3 MB | est. as the lit disc | - | `planet-discs-2` | - |
| Star coronas | - | field boxes in BRICKS | 5 MB | est. 60 reads at a ray for 2 x 2 | > 300 px | `stars-look` | - |

**Build order:** pass and join; totals on the card; remnants moved over; disc with stream; light paths from the lensing system; jets; then pulsar wind, planet-forming discs, coronas.

## 12. To time next

`node tools/objects/object-speed/timing.mjs`, open the address it prints, wait, paste back the last box. Any plain server of `photoreal` works too: `python3 -m http.server 8123`, then `/tools/objects/object-speed/timing.html`. (The old page failed when the folder's path held a space: the server took its own address with `%20` in it for a file name. Cured, and tested from such a folder: `check_timing.mjs`.)

| Row | Setting | Tells |
|---|---|---|
| every object, fills the view | `before` | the old way in, to compare with section 3 |
| | `one` | the same rays without the 183 MB buffer, through the fill |
| | `quality`, `default`, `cheap` | 4, 8, 16 pixels a ray; `rays` and `fill` apart |
| hole | all | what the table of paths saves (`before` uses it too) |
| 300 small ones | 0, 2, 8 portraits a frame | cards alone, normal use, a crowd turning |
| any disc | `?every=1` against 4 | the flow maps |
| any | `?kappa=.5` `?block=4x2` `?step=1` `?cut=.004` | one value at a time |
| `?mode=fps` | all | frames a second without waiting for the card; 95 % of frames under; frames later than 25 ms |

The page moves the camera by 6 degrees a second, so that reuse has to work for its living.

## 13. What still gives it away

1. **Beside the hole**, grain along the disc's inner edge, for some frames wherever the gas moves fast across a hard edge.
2. **A disc's fine detail in motion** is a sixth weaker at the default than with one ray a pixel. Side by side it shows; alone it does not.
3. **Specks smaller than a block** at a torn rim flicker when the disc turns: four rays miss them and nothing says how they moved.
4. **A see-through shell in a fast turn** has two motions and gets one. It goes soft rather than doubling.
5. **A remnant's bright limb** beads slightly at 8 pixels a ray, seen at full size.
6. **The first frames after a cut** are soft: 4, 8 or 16 of them, by setting.
7. **The lit disc** is still 6 % darker than the original at the default step.
8. **A portrait of a disc** is up to a second old, so near 20 pixels its inner gas moves in fades, not smoothly.
9. **The rim's dither**: fine dots in thin gas at one ray a pixel, which the reuse hands on faithfully.

## 14. Weakest points

1. **Nothing new here has been timed.** The fill runs on every covered pixel and could cost more than the rays it saves on a small view.
2. Only the three proof objects and the hole run. "The rest" in section 11 is a plan.
3. The hole's table is for one hole in view and no spin.
4. Error curves are at 800 x 450. At full size a block covers less of the object, so they should be better there, but this was only looked at, not measured.
5. The jet's 14 MB is for one jet. Ten different ones in view would need shared shapes or smaller grids.
6. The correction for turning gas uses one slope of colour with shift, taken at 8 GM/c2; closer in, carried colours are a little off.
7. Between 20 and about 60 pixels in radius a disc still sends several rays a pixel, divided by the block size.

**Settings to open next time:** arxiv.org, research.nvidia.com, advances.realtimerendering.com, ebruneton.github.io.
