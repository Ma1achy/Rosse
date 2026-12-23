# Photo real: past the uncanny

23 Dec 2026. Job `photo-real`, owner of "Past the uncanny" in `docs/briefs/PLANETS.md`. Code: `photoreal/tools/objects/photo-real/` (Rust, no packages; Python for the camera). Pictures: branch `cloud/photo-real-images`. Sources and photograph links: `photo-real-sources.md`.

**What to know first**

- Three scenes, each drawn whole by one small path tracer with **no denoiser**: A, a mountain valley; B, a wood floor; C, a lake shore.
- **They still do not pass for photographs at full size.** Fresh judges, told nothing, called every one of ours a rendering; most say it passes as a thumbnail. Section 4 gives every verdict.
- **No photograph on the brief's list could be opened**, and no paper read in full: the network refused every picture and paper host. The links are found by search, not looked at. The only real photograph measured is a sample picture inside a Python package. The side-by-side sheet the brief asks for is therefore still owed.
- Nothing here has been timed on a graphics card. Costs are counts.

**Labels.** MEASURED (here, by the tools named) · COUNTED · DERIVED · SEARCH (a search summary) · PRIOR (memory) · OURS (a choice).

## 1. What makes a picture look wrong, in the order it shows

Ranked by how much each fix moved the picture, from the rounds in section 4.

| Rank | Cause | Cure | Where |
|---|---|---|---|
| 1 | Steep ground drawn from a height map: folds, drips, painted lines | The cliff is a sheet over *(way along the wall, height)* that gives depth into the hill. Beds, joints, lost blocks and roofs are form | `rock.rs` |
| 2 | One size of stone, lying on the ground | True broken stones in every size from 6.5 m down to a pixel, sunk by a random share, with soil risen against them | `stone.rs`, `valley.rs`, `contact.rs` |
| 3 | Smooth noise for broken rock | Flat facets with edges, at four sizes. Noise alone reads as cloth or clay | `noise.rs` `facet` |
| 4 | Fill light by a constant | Sun, sky and every bounce traced, in one unit | `air.rs`, `draw.rs`, `cache.rs` |
| 5 | Between the smallest drawn stone and the soil: nothing | Speckle nearly as strong at every size, down to the pixel, fixed to the ground | `noise.rs` `grain` |
| 6 | One colour for a material | Colour from what happened: skin, fresh break, rain track, iron, crust, dust; each bed its own tone | `tint.rs` |
| 7 | Blacks too bright, no shoulder | A camera's own curve, glare, fall-off, sensor noise | `camera.py` |
| 8 | An empty sky | Thin ice cloud, about a tenth deep | `air.rs` `heaven` |

## 2. The shared parts

Each has a CPU form (the truth) and a form for the live engine in `gpu/parts.wgsl`: portable compute, default limits, no optional feature, one knob `knob.e` (error allowed on screen, in pixels; every footprint is multiplied by it). `gpu/check.cjs` runs that file in WebGPU and compares it with the Rust.

### Light: `air.rs`, `cache.rs`

- **Use.** `Air::new(height, sun, star, haze, haze_depth)`. Then `beam(z)` for sunlight, `sky(d)`, `heaven(d)` for rays the eye follows, `thru(o, d, t)` and `between(...)` for the air on a stretch. Set `shade` under trees and `cirrus` for thin cloud.
- **Fixes.** Shadow colour and strength, haze by distance and colour, the milky veil in woods (the air under a canopy is itself shaded).
- **Rests on.** Bruneton's and Hillaire's coefficients and closure (PRIOR); clean mountain air 10 to 30 per million metres (SEARCH, source 5). MEASURED: sun to sky on flat ground 1.25, 3.70 and 5.87 at 10, 30 and 60 degrees, against 0.9, 3.6 and 5.7 in the table built from published numbers (source 1). At 2 km clean air takes 5 % in green.
- **Kept light.** `Cache` holds, in cells of the world, the mean light that arrives, and sunlight apart in four cell widths. A bounced ray stands for a wide cone, so it reads sunlight averaged over a patch a sixth of its length across. What the eye sees directly is always traced. MEASURED in the wood, against every bounce traced: mean light 0.994, middle of 8-pixel blocks 0.993, nine tenths of them within about 7 %, for 10 million rays against 162 million.
- **For the live engine.** Air: two tables (128 x 48, 32 x 16) and the sky (512 x 256), 1.1 MB as half floats; per pixel 1 sky read, or 2 table reads and 1 shadow test for the air. Kept light: use the cells of `rock-look`, which already run as compute, and add the sunlight-by-width layers. That job found a patent close to cells found by hashing (US 12067667); ours are found by hashing too, so **address them by the octree's own bricks before this goes live**.

### Steep rock: `rock.rs`

- **Use.** `Strata::carbonate(seed, dip, low, high, scale)`, then `face(s, z, footprint)`: metres into the rock, how fresh the break is, whether in a crack, which bed. A new rock is a new list of `Unit`s. `Wall` in `valley.rs` adds gullies, spurs, benches and scree from a foot line in plan.
- **Fixes.** Drips, painted lines, even strata, smooth folds.
- **Rests on.** Lognormal beds (source 9; spread of ln here 0.79 MEASURED, 0.6 to 1.0 PRIOR); about one bed in five pinches out (source 10); joints spaced like the bed is thick, 0.7 to 1.8 (source 11); a few master joints through many beds; roughness near Hurst 0.8 (source 12, PRIOR).
- **Limit.** Depth is single-valued along the wall's normal, so caves and free-standing towers need a body of their own. A foot line that bulges toward the eye folds the sheet: keep its radius larger than the wall is deep.

### Ground contact: `contact.rs`, `stone.rs`

- **Use.** `stones(land, kinds, ...)` strews solids and returns where they lie; `Bank::new(list, lee)` and `at(x, y)` give the rise of the soil and the share of fines.
- **Fixes.** Stones on clean lines, one-size gravel, chips on the surface.
- **Rests on.** Broken stone is on average a box (PRIOR here; Domokos 2020 in `ground-close.md`); scree near 35 degrees and concave (source 14).

### Colour that varies: `tint.rs`

- **Use.** Fill in `Lived` (fresh, crack, run, rust, crust, dust, kind, bed) and call `carbonate`. Reflectances only, linear.
- **Fixes.** All rock one tan.
- **Rests on.** Weathered limestone .25 to .40, shale .06 to .20 (PRIOR, source 19); dark streaks follow running water (SEARCH, source 20). **Three channels only:** the plan's shares of substances are still to be put in their place, so this does not yet answer in infrared.

### Camera: `camera.py`

- **Use.** `develop(linear, stops, white, lens, light=...)`.
- **Order.** Glare (1.8 % of light moved: half near, half wide), corner fall-off, exposure that keeps sunlit snow under white, balance for the light on open ground, sensor noise, curve (grey .18 stays, contrast 1.45, long shoulder).
- **Rests on.** Glare .13 to 3 % (source 27), corners -0.3 stop at f/8, snow +1.5 stop (source 28).

### Work, as counts

COUNTED by `tests.rs`: noise calls for one point.

| Pixel on the ground | Rock form: noises | Rock form: facet nets | Rock colour: noises |
|---|---|---|---|
| 5 mm | 20.3 | 4 | 27 |
| 2 cm | 18.3 | 4 | 21 |
| 10 cm | 16.3 | 4 | 14 |
| 50 cm | 14.3 | 3 | 8 |
| 2 m | 12.3 | 1 | 3 |
| 8 m | 11.3 | 0 | 0 |

One noise is 8 hashes, one facet net 27. At 3024 x 1890 (5.72 M pixels), DERIVED:

| Part | If asked afresh for every pixel | As the engine should do it |
|---|---|---|
| Rock form and colour, 10 cm a pixel, rock everywhere | 173 M noises, 23 M nets: 2.0 G hashes. **Too dear** | Baked into pages: a 64 x 64 page is 124 k noises and 16 k nets; 12 pages a frame 1.5 M and 0.2 M. Per pixel only the page reads |
| Soil at stones | up to 8 stones a cell: 46 M short sums | Into the page as well |
| Air | 5.7 M sky or 11.4 M table reads, 5.7 M shadow tests | Air at a quarter of the pixels: 1.4 M shadow tests |
| Camera | 3 powers a pixel; glare as the engine's telescope pass | The same |

**Knob.** e = 2 drops one octave everywhere, about 2 noises for the form and 6 for the colour of a point. Cost falls with distance by itself: no switch, no radius.

## 3. The scenes

| | Place | Lens, eye | Sun | Air |
|---|---|---|---|---|
| A | Glacial valley in layered limestone, 1900 m, late spring | 28 mm, f/11, 1.65 m over an old moraine | 31 degrees high, behind on the left | 18 per million metres |
| B | Old beech and oak wood, 250 m, early autumn | 35 mm, f/8, 1.45 m | 47 degrees high, ahead on the left | shaded by the canopy |
| C | Shore of a clear lake, 1100 m | 28 mm, f/11, 1.6 m | 40 degrees high, behind on the left | 26 per million metres |

- **B**: every leaf is a lobed or oval shape, folded and curled, dropped on a height map that it then raises, so litter truly piles. Fronds have cut side leaves; moss is shoots; bark is displaced; beech keeps wrinkles and the eyes of shed limbs.
- **C**: water is a sheet with waves; those too small to draw become a spread of slopes. Light on the bed is gathered by the same waves. Red is taken first (.37, .078, .062 per metre: pure water, plus a little brown matter, OURS).

@@ROUNDS@@
