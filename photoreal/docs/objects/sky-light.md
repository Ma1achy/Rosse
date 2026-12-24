# Sky light: one light for air, haze, fog and cloud

23 Dec 2026, branch `cloud/sky-light`. Code: `photoreal/tools/objects/sky-light/`. Pictures: `cloud/sky-light-images`. Sources: `light-rendering-review.md`. Shapes are not ours: air and haze from `planet-air`, clouds, fog and weather from `planet-clouds` (its fourth pass), ground from `planet-surfaces`; all are called, none copied or changed.

**Labels** as in `COMMON.md`. Nothing is READ: every paper and picture host refused again. DERIVED: our own test, repeatable with the named command. OURS: a choice.

## 1. In short

1. **A truth.** A tracer that follows light through the whole scene, every scattering. It meets the I3RC step cloud (up .4765, down .3249, lost .1986, against .4767, .3247, .1986 in the MYSTIC report) and Chandrasekhar's exact law, and keeps light to .1 %.
2. **One method for everything.** The star's beam is kept apart and looked up in a small table; all other light lives in a block of cells round the eye, four numbers a cell for each band, carried along 24 directions. Air, haze, fog, cloud, ice, ground and sea pass light to each other through that one record. No constant was fitted to a cloud, and no code knows which planet it is on.
3. **Against the truth**: 16 regions in ten places, mean size of the bias 6 % and rms 16 %, the truth's own noise included. What we had: 31 and 40. Octaves: 42 and 49. Six-direction light volume, as in games: 15 and 28. Three passes with a coarse start do the work of sixteen.
4. **It fails in one place we know the cause of**: a star near the horizon and an eye that skims cloud or fog toward it. There it is up to 42 % too dark. From orbit at the day-night line it is 14 % too dark, 31 % rms.
5. **Cost by count, not timed**: light update about .8 ms a frame; sky and clouds about 3 ms at 3024 x 1890 in a cloud field and 5 under broken cloud (aim: 4), and only if one pixel in 16 is marched and the rest rebuilt, which is not built.
6. **No photograph was compared.** The network refused every one.

## 2. What was wrong before, and the cause

| Recorded weak point | Cause | Now |
|---|---|---|
| The shaded side of a tower is one flat blue-grey | sky and neighbours were a single number | each cell holds light from its own sky, ground and neighbours |
| Later light in air ignores clouds and mountains | solved for a planet without them | the grid adds the difference that cloud and hills make |
| Fog has a crude depth law | no light solved inside it | the same grid, in flat cells |
| Lightning lights cloud like a lamp | a decay with distance | its light starts in the cells and is carried like any other |
| Shafts computed but hardly seen | even haze, no light between | star depth in the same block, uneven haze, light round the shafts from the grid |
| Cloud light is a fitted slab with two added rules | - | replaced |

## 3. The truth (`truth.rs`)

Light is traced backward from the eye by chance, with null collisions, in spherical air with haze, cloud, ice, fog, ground and sea, phase functions by band. Lightning, which paths from the eye never find inside a storm, is traced forward from the channel and joined to the eye.

**Not free of bias in four ways, all stated:** rays are straight; no polarisation; from the third turn cloud particles turn all bands alike (their g differs by .002); and starlight after the first scattering uses a phase function blurred by 1.2 degrees, or, when the eye looks more than 35 degrees from the star, by 5 degrees for the second to fourth and 14 after that.

| Test (`cargo test --release`) | Result |
|---|---|
| I3RC case 1, star at 60 degrees, albedo .99 | up .4765, down .3249, lost .1986, each +- .0004; report .47666, .32473, .19861 |
| Isotropic scattering, very deep, albedo .9, three view angles | within .2 % of Chandrasekhar's law, whose H function our solver gives as 2.908 at 1 (known 2.9078) |
| Light kept without absorption, step cloud | to .1 % |
| Clear air, against planet-air's independent solver | 1-2 % at five places in the sky |
| The blur | four views in a cloud of depth 5: 0.1 to 1.7 % (noise of the test 1-3 %) |

The I3RC's own tables could not be opened, so only one of its four step-cloud experiments is checked against numbers from outside, and those came through a search engine's text.

**Faults the tests found in the truth itself**, both worth knowing. The solver's table of sunlight leaves the haze's forward peak in the beam; the tracer, which scatters that peak itself, counted it twice and was 2 % too bright. And carrying four bands on one path multiplies slightly unlike weights: after some hundred scatterings nearly all light sits in a few huge ones. In a storm this hid the light of a flash almost completely.

## 4. The method (`grid.rs`, `phase.rs`, `look.rs`)

**The beam.** Starlight reaching a point has been bent many times by a little. Its spread by angle after depth t is known exactly in the small-angle limit: each moment falls as exp(-t (1 - chi_l)). So light turned once more toward the eye is one table, S(angle, depth), 256 x 24. Silver linings, coronas, glories and halos are in it, and fade with depth as they should. Its two lowest moments are left to the grid.

**Haze** has the same table, one for each kind in the air record. planet-air's solution holds its light up to the fourth moment; what is finer is bent by the law above. Its depth toward the star needs no march: it is the ratio of two sunlight tables, one with the haze's peak kept in the beam and one without.

**The grid.** The rest of the light is even enough for four numbers: its mean and its flow. The medium is first scaled (a share g^2 of each particle's peak counts as not scattered), then light is carried along 24 directions, plane of cells after plane.
- *Which directions.* (+-.296, +-.296, +-.908) and turns. Two conditions fix them: the averages of the squares are exact, and so is the light through a face in even light.
- *Balance.* A cell gives out exactly what the lines lose in it; its source may lean from side to side, or thick cells would leak.
- *Uneven cells.* The density used is the one that lets as much light through as the uneven one does.
- *Flat cells* work as well as cubes: decks from orbit use cells 4 km wide and .56 km high.
- *Coming to rest.* Coarse blocks give the start; then what a pass still changes is spread by the coarse blocks and added back.
- *Edges.* A block takes light from the next wider one, the widest from planet-air's solution. Only the difference against cloudless air is added to that solution, so there is no seam and nothing changes where there is no cloud.
- *Ground.* Columns know their slope and reflectance; what falls on them comes back next pass. Lamps and lava are light the ground gives off by itself.
- *Reading.* The eye reads the block through a smooth kernel that counts a cell by what it scatters, or cloud edges stripe. Star depth between cells is blended as light let through, not as depth.
- *Sea.* It throws the beam back as a mirror does by angle, spread evenly over the waves.
- *More than one star, and the moon,* are more beams into the same block. Airglow and starlight come in from outside.

**The eye.** The march looks through the scaled cloud, with the table S less what that already lets through; within 5 degrees of a star it looks through the true cloud, and between 5 and 14 it blends. Both splits are exact; they differ in how much detail by angle they need from the grid.

### An idea that failed
The first grid ran along the 26 lines to a cell's neighbours. Those are the points of Lebedev's 26-point rule, exact to degree 7, and no value ever has to be read between cells. It failed: 8 of the 26 lines are level, so on top of a flat cloud they never leave it and count as a third of the light. The top of a slab came out 25-50 % too bright. The usual 24-direction set was next: 5 % too dark, because it lets 4.6 % too much out of each face. The set above cures both.

### How good scaling can be (`slab1d.py`, `grid_in_a_slab`)
A slab of real drops, no loss, against 40 streams with the full phase function: mean light at .02 to .95 of the depth.

| | Depth 8, star cosine .8 | 30, .8 | 30, .3 |
|---|---|---|---|
| Four numbers a cell at best, share chi_2 | .96-1.06 | .97-1.00 | .99-1.12 |
| the same, share g^2 (**used**) | .98-1.08 | .99-1.02 | .95-1.05 |
| Nine numbers, share chi_3 | .99-1.03 | .995-1.006 | .99-1.03 |
| The grid, cubes | .98-1.13 | .96-1.04 | .94-1.05 |
| The grid, cells 5 times wider than high | .97-1.08 | .96-1.02 | .92-1.09 |

So nine numbers would be the next step if four are not enough; it costs 2.2 times the memory.

## 5. Bake-off

Ten places of 240 x 168, `bakeoff.sh` and `score.py`. In each cell: bias of brightness in %, then rms over blocks of 8 x 8 pixels in %, against the truth. The truth's own noise is in the last column and is still inside the rms. Regions are rules on what a pixel sees (depth, depth to the star, angle to the star), not boxes drawn by hand.

| Region | **Grid (ours)** | Before (`planet-clouds`) | Octaves | Similarity slab | One bounce of sky | Diffusion | Flux-limited | Six directions, 16 passes | Noise |
|---|---|---|---|---|---|---|---|---|---|
| Lit side | **-5 / 7** | -0 / 12 | -37 / 38 | -21 / 22 | -35 / 36 | -37 / 38 | -34 / 35 | -4 / 8 | 3 |
| Shaded side | **+5 / 7** | -7 / 9 | -33 / 33 | +9 / 15 | -18 / 21 | -27 / 27 | -26 / 26 | +12 / 15 | 4 |
| Core | **-6 / 8** | -8 / 11 | -43 / 42 | -23 / 24 | -40 / 40 | -36 / 36 | -33 / 33 | -7 / 10 | 3 |
| Silver lining | **+2 / 15** | +3 / 20 | -50 / 53 | -3 / 14 | -49 / 51 | +0 / 15 | +0 / 15 | +3 / 16 | 9 |
| Backlit body | **-2 / 13** | +6 / 39 | -29 / 30 | -7 / 16 | -25 / 25 | -21 / 22 | -19 / 21 | -8 / 15 | 10 |
| Dark creases | **-10 / 11** | -21 / 22 | -53 / 52 | -32 / 33 | -48 / 47 | -42 / 42 | -36 / 36 | +0 / 7 | 4 |
| Storm underside | **+3 / 14** | -37 / 35 | -58 / 52 | -16 / 24 | -43 / 40 | -34 / 32 | -27 / 27 | -7 / 37 | 9 |
| Gaps between clouds | **-1 / 4** | -2 / 5 | -2 / 5 | -2 / 5 | -5 / 11 | -6 / 10 | -6 / 9 | +11 / 21 | 1 |
| Cloud field, all | **-6 / 8** | -10 / 16 | -33 / 34 | -24 / 24 | -27 / 29 | -46 / 46 | -40 / 41 | +18 / 29 | 3 |
| Tower, lit | **-9 / 14** | -31 / 32 | -62 / 61 | -46 / 45 | -58 / 56 | -44 / 44 | -33 / 35 | -27 / 30 | 5 |
| Tower, shaded | **+6 / 13** | -44 / 42 | -48 / 44 | -1 / 28 | -32 / 31 | -25 / 25 | -19 / 21 | -2 / 30 | 5 |
| Day-night line, orbit | **-14 / 31** | +30 / 105 | +17 / 108 | +41 / 191 | +18 / 110 | - | - | +8 / 73 | 13 |
| Fog from inside | **+0 / 9** | +127 / 107 | -70 / 67 | -7 / 13 | -69 / 66 | -1 / 9 | -1 / 9 | +10 / 16 | 4 |
| Twilight | **+4 / 13** | -70 / 68 | -17 / 26 | -19 / 30 | -2 / 25 | +0 / 20 | +0 / 20 | -22 / 24 | 9 |
| Moonlight | **+0 / 7** | -5 / 14 | -27 / 32 | -23 / 25 | -21 / 30 | -43 / 44 | -38 / 39 | +8 / 19 | 4 |
| Lightning inside | **+26 / 87** | -100 / 100 | -100 / 100 | -100 / 100 | -100 / 100 | -16 / 41 | +36 / 79 | -100 / 100 | 17 |
| Mean of the sizes | 6 / 16 | 31 / 40 | 42 / 49 | 24 / 38 | 37 / 45 | 25 / 30 | 23 / 30 | 15 / 28 | |
| The same without lightning | 5 / 12 | 27 / 36 | 39 / 45 | 18 / 34 | 33 / 41 | 26 / 29 | 22 / 26 | 10 / 23 | |
Colour error (uv x 1000, mean of the rows): grid 3.9, before 7.6, octaves 9.4, slab 7.5, one bounce 8.3, diffusion 6.1, flux-limited 4.9, six directions 8.2

**Read this table with two cautions.** Five of the methods have no law for light born inside a cloud, or had not carried it far enough, so the last row leaves lightning out. And ours was built while looking at these ten places; the others were run as published or as found, not tuned. The 16 pictures of section 7 were compared with the truth only once the method stood, and that did turn up two faults in it.

- **Before**: the fitted slab with its two rules. Good on a lit heap, for which it was fitted; more than twice as bright as it should be inside fog, 70 % too dark after sunset. It has no law for light from a flash at all, so its -100 there is not a measured failure but a missing part.
- **Octaves** lose light everywhere, most where cloud is thick. Raising the fitted numbers would mend one row and spoil another.
- **Similarity slab**: right in level at the edges, but it knows no neighbours: lit towers are 46 % too dark.
- **One bounce of sky**: octaves for the star, sky and ground seen once through the cloud. Better than octaves alone, still 20-60 % dark where cloud is thick.
- **Diffusion** is cheap to hold and good in fog; it fails where clouds are small, 40-46 % dark in a field.
- **Six directions**, no coarse start, is the light volume of many games: about the right level, light smeared along the axes.
- **The network was not tried**: the brief allows it only where a physical method loses, and none is needed at 10 %.
- **Our own idea** is the split of the beam with the table of small bends, plus the coarse correction of a grid that adds only the difference to a planet's air. Its parts have ancestors, named in the review.

### Speed against error

![](speed-error.png) (on `cloud/sky-light-images`; `curves.sh`, `curves.py`, `curveplot.py`). Heap, twilight and fog; rms in %, the truth's noise taken off.

| Knob | Values | rms |
|---|---|---|
| Passes, 24 directions, from a clear sky | 1, 2, 4, 8, 16, 32 | 35, 29, 20, 12, 8, 7 |
| Passes, six directions | the same | 34, 28, 21, 15, 14, 14 |
| **Ours**, coarse start | 2, 2.7, 3.3 | 11, 8, 7 |
| Cell | 1, 2, 4 times wider | 7, 10, 16 |
| Eye's steps | a quarter, half, full, double | 7.1, 6.9, 7.2, 7.6 |
| Short steps to the star | 0, 1, 3, 6 | 7.0, 7.0, 6.9, 6.9 |

So passes and cells matter most. Steps four times longer, with one short step to the star, give the cloud field 10.5 % rms against 10.0; but by eye long steps in air fail after sunset (section 8). This table does not see it.

**Where the grid itself is wrong.** From orbit at the day-night line it is 14 % too dark and 31 % rms. The cause was traced to a flat deep cloud with nothing else in the scene (`eye_on_a_deep_cloud`): star 6 degrees up and an eye skimming the cloud toward it, 42 % too dark; the same star seen from above, 12 % too dark; star 64 degrees up, within 4 % from four sides out of five. Light skimming a cloud keeps a strong forward lobe over many turns, and four numbers cannot hold it. Nine numbers would (section 4). Lightning: 7 to 25 % too bright over the bright part of the storm, and up to several times too bright in surroundings that shine at under 5 % of it, because sweeps spread light a little sideways.

## 6. Effects, all from the same transport

| Effect | Cause in the model | Shown |
|---|---|---|
| Colour in shaded cloud from sky, ground, sea | light entering cells from outside and from the ground | `storm-side`, `field` |
| Red and purple light climbing clouds after sunset | sunlight table by height, haze layers of the air record | `sunset`, clip |
| Earth's shadow, pink belt | the same table | `belt` |
| Shafts, soft edges | stored star depth in the air's light; soft by the cell and by uneven haze, not yet by the sun's own width | `shafts` |
| Rays meeting opposite the sun | the same; **no picture shows them** | - |
| Cloud shadow on haze and ground | same block | `field`, `shafts` |
| Bright and dark fog | grid in flat cells | `valley-fog`, `fog-inside`, `fog-sunward` |
| Glow round the sun through thin cloud | table of small bends | `halo`, `fog-inside` |
| Halo, 22 and 46 degrees | rays through hexagonal prisms of five shapes, 37 % smooth | `halo`; peak at 22.2 and 46.2 degrees, unasked |
| Corona, iridescence | even small drops (5 um) in the same table | `corona` |
| Glory | drops of 9 um | `glory`, faint |
| Rainbow | drop table for rain exists; **no rain in these scenes** | - |
| Airglow | planet-air's shells, added for the eye | code; `limb` |
| Town light on cloud, lava | light given off by the ground, off by default | `city` |
| Light over the limb | the air's own depth and the lens | `limb` |
| Moonlight | the moon as a beam | bench only |
| Lightning from inside | light starting in cells | `flash` |
| Sundogs, arcs | need crystals lying flat, so a table with one more angle | not done |

## 7. Pictures and rounds

1600 x 900, three rays a pixel, on `cloud/sky-light-images`. Beside each stands a sheet `NAME-check.png`: truth, ours, error map, both at 480 x 270 with straight rays. The truth is not traced at full size: that would take a day of this machine for the set.

| Picture | Mean, % | Median block, % | rms, % | Truth's noise, % |
|---|---|---|---|---|
| `field` | -5.7 | -2.1 | 10.0 | 7.3 |
| `storm-side` | -4.5 | -3.3 | 11.5 | 10.7 |
| `sunset` | +3.9 | +4.4 | 15.2 | 10.8 |
| `shafts` | +4.8 | +11.4 | 31.4 | 23.0 |
| `valley-fog` | -4.2 | -2.7 | 13.5 | 12.2 |
| `fog-inside` | -4.9 | -0.5 | 21.1 | 15.9 |
| `fog-sunward` | -2.4 | -1.2 | 10.7 | 10.1 |
| `halo` | +0.9 | +9.4 | 24.3 | 21.7 |
| `belt` | -1.6 | +1.4 | 27.3 | 29.0 |
| `flash` | +5.2 | +16.1 | 178.3 | 77.9 |
| `limb` | +11.9 | +3.7 | 102.7 | 65.0 |
| `mars` | +4.7 | +5.8 | 21.2 | 19.6 |
| `red-star` | -5.4 | -1.5 | 11.7 | 9.8 |
| `corona` | +3.9 | +4.6 | 12.1 | 10.9 |
| `glory` | +0.4 | +0.9 | 9.8 | 10.0 |
| `city` | -17.1 | -66.5 | 65.5 | 46.6 |

Blocks of 6 x 6 pixels, leaving out those under .3 % of the brightest. Where rms and noise are alike, nothing more can be said. The ones that stand out: **city**, cloud away from the town far too dark, because 24 directions cannot carry a small lamp's light far sideways (a known fault of all such grids); **fog-inside**, 20-28 % too dark in the fog straight under a low sun, the same missing forward lobe as in section 5; **flash**, whose truth is still very noisy.

| Round | Seen at full size | Done about it |
|---|---|---|
| 1 | Heap right in level; black rings and steps on cloud near the star; storm brown | beam depth from the true march near the eye, table of small bends with its low moments removed |
| 2 | Field like marshmallows, stripes across towers, fog in bands, Mars too bright, Titan olive | light read by a smooth kernel weighted by what scatters; flat cells for fog; new field; Titan left as it is |
| 3 | Tiles on the ground in shadow, no glory, limb black, flash dull | cells under the ground no longer count; drops of 9 um; star placed below the limb; exposure |
| 4 | Field soft and grey, cloud too thin to have an edge; dots along the limb | taller, more crowded clouds lit from the side; more rays at the limb; star depth blended by light let through (orbit rms 48 to 33 %) |
| 5 | The truth beside each picture showed two faults the eye had passed: the glow round the sun on Mars 4.3 times too bright, and fog over near ground 30-50 % too bright; shafts, storm and Mars wrongly exposed | haze's own forward peak was counted in the beam and again in its phase function: the table of small bends now serves haze too (Mars +56 to +4.7 %). Ground seen through fog is now as bright as the ground, not as the air over it (valley fog rms 22 to 14 %). Exposure |

**The clip**, `day-to-night.mp4`: 120 frames of 480 x 270, star from 55 degrees up to 13 below, clouds drifting. Each frame starts from the light of the last and gets two passes. The light swims nowhere the eye can find. Measured (`flicker.py`, blocks of 8 x 8 pixels against the frames before and after): median jump .46 %, 95 blocks in 100 under 4.9 %; by day about .1 %, worst round sunset, 5.5 % on average, where the star moves half a degree a frame and light truly changes that fast. Beside the sun's disc, cloud edges show grain from two rays a pixel. The first take, with long steps in air, drew a curved line over the evening sky; this is the second.

**Shapes** are `cloud/planet-clouds-4` as merged here at `f8460ff7`; its later work is not in these pictures.

## 8. Cost

**Counts are not timings.** Nothing here has been timed on a GPU. The one shader that exists was run on a software WebGPU to check its numbers, not its speed. Milliseconds below are the counts divided by an assumed 30 G reads/s (PRIOR), and are there to rank the parts.

A block is 128 x 128 x 32 cells; three are nested, each four times wider.

| Work | Count | At 30 G reads/s |
|---|---|---|
| One pass, one block | 524,288 cells x 24 directions, about 130 reads of four numbers a cell = 68 M reads | 2.3 ms |
| Spread: a pass of the near block over 6 frames, the middle over 12, the far over 24 | 20 M reads a frame | .7 ms |
| Star depth, an eighth a frame, three blocks | 4.2 M half cells x 2 reads x 3 / 8 | .1 ms |
| Flash, in the frames that have one | four passes of 65,000 cells | 1 ms |
| **Light update, frame** | 23 M reads | **about .8 ms** |

| Memory | |
|---|---|
| Light, 20 bytes a cell | 10.5 MB a block, 31 MB |
| Star depth, RG16F at half cells | 16.8 MB a block, 50 MB |
| Medium, 8 bytes a cell | 4.2 MB a block, 13 MB |
| Tables of small bends | .1 MB a kind of particle |
| **Total** | **about 95 MB** |

**The eye at 3024 x 1890** (5.7 M pixels). Our pictures spend, a ray, mean over the picture: in a cloud field 74 steps in air, 56 in cloud, 226 reads of star depth. That is far too much. Steps in cloud four times longer, and one short step to the star instead of three, cost almost nothing in error (section 5). **Steps in air must stay**: long ones look as good by number but draw a curved line across the sky after sunset, which only the clip showed.

| With long cloud steps, full air steps | Air | Cloud | Star reads | Reads a ray | All pixels | One pixel in 16 |
|---|---|---|---|---|---|---|
| Cloud field | 74 | 23 | 47 | 264 | 1.5 G, 50 ms | 94 M, 3 ms |
| Under broken cloud, shafts | 69 | 62 | 124 | 448 | 2.6 G, 85 ms | 160 M, 5 ms |

Two reads a step in air, three a step in cloud (one filtered fetch of light; our pictures use eight, so this saving is not checked). **So 4 ms for sky and clouds is met in the field and missed under broken cloud, by count, and only with one pixel in 16 marched and the rest rebuilt over frames, which is not built.** The 1 ms for the light update is met, by count.

**A worry for the shader.** A sweep goes plane by plane, so each pass of a 128 x 128 x 32 block is 768 small dispatches with a barrier after each. The barriers may cost more than the reads. Two ways out: sweep all eight corners' directions in one dispatch, or let each cell take last pass's neighbour values (no order, about three times as many passes).

## 9. What we must build

Paths under `photoreal/src/`. No second tree, no separate renderer: the grid is a set of small volumes that the one march reads, keyed by body and cell like the pages of the clouds.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Light blocks | reference `sky-light/src/grid.rs`; shader `gpu/sweep.wgsl`, equal to it | hills in the shader, coarse correction, blocks that scroll with the eye, a pass spread over frames | densities, air tables | 20 bytes a cell: 10.5 MB a block | section 8 | whenever cloud, fog or haze is near | next rows | two blocks, axes only / nine numbers a cell |
| Scaled medium | `grid.rs: medium` | compute pass from the cloud primitive (`shaders/photometric/volume/vt-sample.wgsl`) | shapes | 8 bytes a cell | 8 density reads a half cell, when shapes change | same | `planet-clouds` | 1 read / 8 |
| Star depth | `grid.rs: shade`; light groups in `vt-sample.wgsl:338, 350` | one plane from the one before instead of a march | medium | RG16F at half cells: 16.8 MB a block | 4.2 M points, 2 reads each | same | medium | whole cells / half cells |
| Table of small bends | `phase.rs: table` | two textures 256 x 24, RGBA16F, for each kind of particle | drop size, crystal mix | 98 kB each | 1 read a sample | always | - | - |
| Sky and edge light | `grid.rs: outside, cloudless` | 400 rays a height on the CPU when the star moves half a degree | air tables | 24 x 32 x 16 B | about 13,000 rays | same | `planet-air` tables | - |
| Reads in cloud | `grid.rs: smooth_read` | light times scattering stored beside scattering | blocks | in the blocks | 8 fetches of each texture a cloud sample | near thick cloud | blocks | 1 filtered fetch, with faint steps / 8 |
| Lightning | sparks in `field.rs` | a coarse block of its own for the flash | channel from `planet-clouds` | 1.3 MB | four passes of 65,000 cells in a flash frame | night, storms | blocks | - |
| Ground light | `Ground::glow` | map of lamps or lava | `planet-lava`, a preset | in the land pages | none extra | night | land | - |

**Build order**: 1 star depth and table of small bends in the present cloud march (largest gain for the least work); 2 one light block, sweep over frames; 3 coarse correction and nesting; 4 hills and ground light; 5 lightning; 6 ice kinds.

**What a change of band redoes:** the medium's scaling, the tables and the light, not the shapes. Thermal bands need light given off by cloud, which the source term allows and nobody has filled in.

## 10. What still gives it away

1. **No photograph and no measured sky was compared.** Every host refused (list below). The truth is our own tracer: it can agree with us and both be wrong about drop sizes, haze or the ground.
2. **Low star, low eye, flat cloud**: up to 42 % too dark, and fog under a low sun 20-28 %. It hurts views from orbit near the day-night line most, and that is a view the owner cares about.
3. **Clouds look like soft wool close to.** The light is right on the shape it is given; the shape has no detail under 35-45 m and hills no texture. Both belong to other jobs, but the eye blames the light.
4. **Rainbow, sundogs, arcs and rays meeting opposite the sun** are not in any picture. The first needs rain in the scene; the next two a table with one more angle.
5. **Shaft edges** are soft by the cell and the haze, not by the sun's half degree.
6. **Sea** reflects the beam evenly: no glitter path. `planet-surfaces` owns waves.
7. **Titan is olive** where descent pictures show orange, from the air record's four bands. **Venus** has a scene and no picture worth showing.
8. **Town light** dies away too fast from the town: a small lamp needs more than 24 directions, or a beam of its own like the star.
9. **Lightning** spreads too far sideways into dim neighbours, and faint cell lines show on the neck of the storm.
10. **Snapped edges of blocks**: past the widest block clouds are lit as if alone. No scene here looks far enough to show it; a real planet will.
11. **One band set.** Pictures are in visible light only. Near infrared needs only new tables; thermal needs clouds that glow. The sheet in several bands that `COMMON.md` asks for is not made.
12. **The I3RC check is one of its cases.** Only case 1 at one star angle could be checked against printed numbers.
13. **The limb** has bright dots and streaks in its orange band, where rays graze cloud tops at one even height, and its truth is too noisy (65 %) to judge it. The lower part of the picture is black.
14. **Fog, shafts and town are the least checked**: rms of 21 to 66 % with 16 to 47 % noise in the truth. Shafts are about 11 % too bright in the middle block.

**Hosts tried on 23 Dec 2026 and refused by this machine's network rules:** `i3rc.gsfc.nasa.gov` (the step-cloud tables, wanted most), `earth.gsfc.nasa.gov`, `ntrs.nasa.gov`, `acp.copernicus.org`, `arxiv.org`, `advances.realtimerendering.com`, `cgg.mff.cuni.cz`, `core.ac.uk`, `pmc.ncbi.nlm.nih.gov`, `omlc.org`, `upload.wikimedia.org`, `spectralskylight.github.io`, `ebruneton.github.io`, `eol.jsc.nasa.gov` (photographs of the limb from the station), `photojournal.jpl.nasa.gov` (dusk on Mars).

