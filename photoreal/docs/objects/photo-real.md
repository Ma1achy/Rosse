# Photo real: past the uncanny

23 Dec 2026. Job `photo-real`, owner of "Past the uncanny" in `docs/briefs/PLANETS.md`. Code: `photoreal/tools/objects/photo-real/` (Rust, no packages; Python for the camera). Pictures: branch `cloud/photo-real-images`. Sources and photograph links: `photo-real-sources.md`.

**What to know first**

- Nothing was merged from the other planet branches: `m.rs` and `bvh.rs` come from `ground-close`, and what those jobs learnt was read. No other job calls these parts yet.
- Three scenes, each drawn whole by one small path tracer with **no denoiser**: A, a mountain valley; B, a wood floor; C, a lake shore.
- **They still do not pass for photographs at full size.** Fresh judges, told nothing, called every one of ours a rendering; most say it passes as a thumbnail. Section 4 gives every verdict.
- **No photograph on the brief's list could be opened**, and no paper read in full: the network refused every picture and paper host. The links are found by search, not looked at. The only real photograph measured is a sample picture inside a Python package. The side-by-side sheet the brief asks for is therefore still owed.
- Nothing here has been timed on a graphics card. Costs are counts.

**Labels.** MEASURED (here, by the tools named) · COUNTED · DERIVED · SEARCH (a search summary) · PRIOR (memory) · OURS (a choice).

## 1. What makes a picture look wrong, in the order it shows

Our ranking (OURS), from watching the rounds in section 4; only rank 7 was tried alone, with a judge before and after.

| Rank | Cause | Cure | Where |
|---|---|---|---|
| 1 | Steep ground drawn from a height map: folds, drips, painted lines | The cliff is a sheet over *(way along the wall, height)* that gives depth into the hill. Beds, joints, lost blocks and roofs are form | `rock.rs` |
| 2 | One size of stone, lying on the ground | True broken stones in every size from 6.5 m down to a pixel, sunk by a random share, with soil risen against them | `stone.rs`, `valley.rs`, `contact.rs` |
| 3 | Smooth noise for broken rock | Flat facets with edges, at four sizes. Noise alone reads as cloth or clay | `noise.rs` `facet` |
| 4 | Fill light by a constant | Sun, sky and every bounce traced, in one unit | `air.rs`, `draw.rs`, `cache.rs` |
| 5 | Between the smallest drawn stone and the soil: nothing | Speckle nearly as strong at every size, down to the pixel, fixed to the ground | `noise.rs` `grain` |
| 6 | One colour for a material | Colour from what happened: skin, fresh break, rain track, iron, crust, dust; each bed its own tone | `tint.rs` |
| 7 | Blacks too bright, contrast a third to a half of a photograph's | A camera's own curve, glare, fall-off, sensor noise. By itself, on the same light, this took the judge from 93 % to about 90 %, and to 55 % at thumbnail size | `camera.py` |
| 8 | An empty sky | Thin ice cloud, about a tenth deep | `air.rs` `heaven` |

## 2. The shared parts

Each has a CPU form (the truth) and a form for the live engine in `gpu/parts.wgsl`: portable compute, default limits, no optional feature, one knob `knob.e` (error allowed on screen, in pixels; every footprint is multiplied by it). `gpu/check.cjs` runs that file in WebGPU (software here) and compares rock form, noise, rock colour, passage through air and grain with the Rust: 640 points, worst difference 0.00005. The soil (`bank`), added air (`between`), sky lookup and camera (`film`) compile there but are **not** compared.

### Light: `air.rs`, `cache.rs`

- **Use.** `Air::new(height, sun, star, haze, haze_depth)`. Then `beam(z)` for sunlight, `sky(d)`, `heaven(d)` for rays the eye follows, `thru(o, d, t)` and `between(...)` for the air on a stretch. Set `shade` under trees and `cirrus` for thin cloud.
- **Fixes.** Shadow colour and strength, haze by distance and colour, the milky veil in woods (the air under a canopy is itself shaded).
- **Rests on.** Bruneton's and Hillaire's coefficients and closure (PRIOR); clean mountain air 10 to 30 per million metres (SEARCH, source 5). MEASURED: sun to sky on flat ground 1.25, 3.70 and 5.87 at 10, 30 and 60 degrees, against 0.9, 3.6 and 5.7 in the table built from published numbers (source 1). At 2 km clean air takes 5 % in green.
- **Kept light.** `Cache` holds, in cells of the world, the mean light that arrives, and sunlight apart in four cell widths. A bounced ray stands for a wide cone, so it reads sunlight averaged over a patch a sixth of its length across. What the eye sees directly is always traced. MEASURED in the wood, against every bounce traced: mean light 0.994, middle of 8-pixel blocks 0.993, nine tenths of them within about 7 %, for 10 million rays against 162 million. `Guide` learns in the same first pass where light comes from and sends half the first bounces there, weighed so that the mean stays: mean 0.995, grain on a shaded trunk 21 % lower for the same rays (MEASURED). On the CPU the stores take about 270 MB each; at 3024 x 1890 the first one fills in A and C, and what finds no room is simply traced on.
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
- **Order.** Glare (1.8 % of light moved: half near, half wide), corner fall-off, exposure that keeps sunlit snow under white, balance for the light on open ground, sensor noise, curve (grey .18 stays, contrast 1.7, a toe, a long shoulder; a third of it on each colour, the rest on brightness).
- **Found late.** The first curve had contrast 1.45 and no toe. The table in section 5 showed blacks at 33 to 47 where photographs have 4 to 26. Contrast 1.7 and the toe are OURS, set by eye between that and texture in the shade.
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
| B | Old beech and oak wood, 250 m, early autumn | 35 mm, f/8, 1.45 m | 43 degrees high, on the left, a little ahead | shaded by the canopy |
| C | Shore of a clear lake, 1100 m | 28 mm, f/11, 1.6 m | 40 degrees high, behind on the left | 26 per million metres |

- **B**: every leaf is a lobed or oval shape, folded and curled, dropped on a height map that it then raises, so litter truly piles. Fronds have cut side leaves; moss is shoots; bark is displaced; beech keeps wrinkles and the eyes of shed limbs.
- **C**: water is a sheet with waves; those too small to draw become a spread of slopes. Light on the bed is gathered by the same waves. Red is taken first (.37, .078, .062 per metre: pure water, plus a little brown matter, OURS).

## 4. Rounds and verdicts

A verdict is a fresh judge's answer to "photograph or rendering, and how sure". It saw only our picture and five descriptions of photographs; it was not told what had changed. Not every round was judged: "-" means looked at by us only. **Control:** the same questions about a real photograph (a palace over a lake) gave "photograph, 98 %". That control is weak: the judge knew the place, and the picture is small.

**A, the valley**

| Round | Changed, at its cause | Judge |
|---|---|---|
| 0 | The picture we began from | - |
| 1 | New: walls as sheets over (along, height), stones in every size, sky and bounces traced | - |
| 2 | Spurs, dipping beds, leaning gullies; camera curve with true blacks | - |
| 3 | Flat facets in place of noise; fans that end | rendering, 93 % |
| 4 | Walls had been wound inside out and leaked light; soil banked at stones; stones grouped by source; snow with a rim | - |
| 5, 6 | Scree nearer; a hole at the crest found | rendering, 97 % (85 % without the hole) |
| 7, 8 | Creased forms for buttresses; scree measured from the true valley floor; lichen and grain on near stones | - |
| 9, 10 | The headwall's foot straightened (its sheet had folded: that was the hole); fans measured in plan, with a test for steps | - |
| 11 | All of these at 48 rays | rendering, 93 % |
| 12, 13 | Speckle below the pixel, turf with edges, tufts, drainage lines, snow lip and dirt, thin cloud | rendering, 93 % |
| 14 | Rubble hides the bed colours of soft benches; gullies no deeper than twice their width; deeper lost blocks; brighter cloud | - |
| 13b | Round 13 developed again with the second camera curve, nothing drawn anew | rendering, 90 %; 55 % at thumbnail size |
| Final | Round 14 with the second camera curve, 3024 x 1890, 64 samples (194 rays) a pixel | rendering, **85 %; 60 % at a glance.** "First second: very little" |

For long the percentage hardly moved, but what was named did. At first it was the light, the rock and the whole back wall. By round 11 the judge called the back wall "the strongest part" and the faults were ground cover; by round 13 it said the back wall at normal size was "convincing, close to the Chinese Wall".

**B, the wood floor**

| Round | Changed, at its cause | Judge |
|---|---|---|
| 0 | The picture we began from | - |
| 1 | New: every leaf a shape that falls and piles, fronds, moss, bark, grown trees | - |
| 2 | Air under trees shaded (the milky veil); light kept in the world | - |
| 3, 4 | 64 rays | rendering, 97 % |
| 5 | Beech bark with wrinkles and limb scars; log with bark edges and grained wood; three times the litter, rotted below; sunlight kept by width; sample sets scrambled | rendering, 96 % |
| 6, 7 | Directions of light learnt; leaves drift against log and trunks; sagging log; sun from the side | - |
| 8 | The same with the second camera curve, 3024 x 1890, 64 samples (260 rays) a pixel | rendering, 96 %. "The big trunk reads as cast concrete", named first by all three judges |
| Final | Stems lean and are fluted; roots of their own strength and direction; beech bark in large patches; old bark broken into plates; 261 rays a pixel | rendering, **96 %.** "A good one: at thumbnail size it could pass" |

**C, the lake shore**

| Round | Changed, at its cause | Judge |
|---|---|---|
| 0 | The picture we began from | - |
| 1, 2 | New: walls from A, 110 000 grown conifers, water with waves, round stones | rendering, 93 % |
| 3 | Calm and ruffled lanes; stands of different age, larch-like trees, dead groups, avalanche tracks, boulders and trunks on the far shore; thin cloud | - |
| 4 | Sample sets scrambled | - |
| 5 | Rays into deep water had been given bright sky from below: that was the grey band | - |
| 6 | Nearer ripples, less turquoise, dry shore | rendering, 93 % |
| 7, 8 | Gullies two and a half times as far apart, so the wall is no curtain; scrub and rock in the clearings; softer wind lanes | - |
| 9 | Fans measured from the ground they lie on, with a test for steps | - |
| Final | Second camera curve, 3024 x 1890, 64 samples (283 rays) a pixel | rendering, **88 %.** "A strong one: at thumbnail size it could pass" |

**Faults of our own worth knowing**

1. *One sample sequence with shifted starts for every use.* Looks fine for each use alone; uses taken together are tied, and the error never settles. It gave pepper in shade and glitter on water. Now each use has its own scrambled set, with a test.
2. *A sheet wound inside out* still shades correctly if normals are turned to the eye, and hides leaks. Faces seen from behind now give no light.
3. *Smooth maximum of two heights* lifts the ground wherever they are close, even where one of them is nought. A thing that ends must first dip under what it lies on.
4. *A growth law with a fixed length in it* (the flare of a trunk's foot) grew a giant disc from a sapling. Lengths go with the width of the stem.
5. *Binding thousands of small leaf copies into larger bodies* did not make rays faster (6.0 against 5.7 s) and took seven times the memory. Taken out again.

## 5. Measured, ours beside photographs

`measure.py`, on the finished pictures. *slope*: fall of power with frequency (natural pictures 2.0, one spread 1.5 to 2.6: SEARCH, source 6). *kurt*: peakedness of the finest detail. *c2* to *c128*: contrast of detail 2 to 128 pixels wide. *p1*, *p50*, *p99*: brightness on screen. **Only three photographs could be measured:** the sample pictures of two Python packages (scikit-learn, scikit-image): a palace over a lake, gravel, grass. None is of our subjects, and the two grounds are close-ups without colour, so read the first line for blacks and overall contrast, and nothing finer.

| picture | slope | kurt | c2 | c8 | c32 | c128 | p1 | p50 | p99 | sat |
|---|---|---|---|---|---|---|---|---|---|---|
| photograph_palace | 1.93 | 8.2 | 0.37 | 0.18 | 0.22 | 0.38 | 4 | 158 | 251 | 0.27 |
| photograph_gravel | 1.46 | 7.8 | 0.20 | 0.24 | 0.14 | 0.04 | 26 | 132 | 198 | 0.00 |
| photograph_grass | 1.33 | 8.0 | 0.31 | 0.22 | 0.13 | 0.04 | 25 | 121 | 194 | 0.00 |
| A0 | 2.12 | 14.2 | 0.18 | 0.12 | 0.13 | 0.19 | 37 | 158 | 244 | 0.22 |
| A1 | 2.20 | 23.1 | 0.13 | 0.10 | 0.10 | 0.16 | 39 | 147 | 221 | 0.26 |
| A2 | 2.32 | 21.4 | 0.12 | 0.10 | 0.11 | 0.14 | 33 | 130 | 219 | 0.27 |
| A3 | 2.15 | 19.4 | 0.16 | 0.12 | 0.11 | 0.13 | 31 | 131 | 220 | 0.27 |
| A5 | 2.01 | 19.1 | 0.16 | 0.13 | 0.11 | 0.13 | 29 | 132 | 218 | 0.26 |
| A6 | 2.06 | 17.2 | 0.14 | 0.12 | 0.11 | 0.11 | 32 | 131 | 218 | 0.26 |
| A9 | 2.17 | 16.8 | 0.14 | 0.11 | 0.12 | 0.15 | 29 | 130 | 215 | 0.26 |
| A11 | 2.27 | 19.5 | 0.13 | 0.11 | 0.11 | 0.12 | 31 | 129 | 222 | 0.28 |
| A13 | 2.26 | 19.4 | 0.12 | 0.11 | 0.12 | 0.12 | 33 | 127 | 223 | 0.27 |
| A14 | 2.22 | 19.3 | 0.13 | 0.11 | 0.12 | 0.13 | 33 | 127 | 222 | 0.27 |
| B0 | 2.41 | 14.2 | 0.14 | 0.09 | 0.11 | 0.13 | 57 | 91 | 250 | 0.25 |
| B4 | 1.83 | 4.2 | 0.42 | 0.21 | 0.20 | 0.17 | 12 | 95 | 240 | 0.30 |
| B5 | 1.94 | 4.6 | 0.34 | 0.20 | 0.18 | 0.17 | 17 | 102 | 238 | 0.34 |
| C0 | 2.47 | 28.0 | 0.04 | 0.06 | 0.09 | 0.13 | 73 | 132 | 229 | 0.14 |
| C2 | 2.34 | 7.1 | 0.12 | 0.08 | 0.09 | 0.11 | 45 | 129 | 228 | 0.31 |
| C6 | 2.42 | 8.7 | 0.10 | 0.07 | 0.08 | 0.11 | 47 | 129 | 228 | 0.30 |
| **A final** | 2.14 | 21.4 | 0.18 | 0.14 | 0.14 | 0.14 | 19 | 131 | 241 | 0.28 |
| **B final** | 1.94 | 6.0 | 0.37 | 0.30 | 0.28 | 0.24 | 1 | 60 | 243 | 0.46 |
| **C final** | 2.34 | 12.5 | 0.13 | 0.09 | 0.09 | 0.12 | 36 | 144 | 240 | 0.30 |


- Every row above the finals was developed with the first camera curve; the finals use the second.
- Contrast of the valley stays under the palace's at every size. Part of that is the subject: a bare pale valley under a high sun has little that is dark.
- **Light** (`light.py`, linear): rock in sun over rock in shade 7.5 to 7.8 in the valley, with shade 1.7 to 1.9 times bluer than sun; litter in a sun fleck over shaded bark 2.5 in the wood. Published for flat open ground under clear sky: 4 to 7, more in high clean air (source 1). A wall that leans to the sun gets more than flat ground, so 7.5 is not out of line.

Not measured, though the brief asks: spread of slopes, and counts of the sizes and gaps of stones, leaves and trees beside photographs. Ours follow stated laws; there was no photograph to count.

## 6. What still gives each picture away

In the order the last judges named them, and what we think the cause is.

**A, valley** (85 %)
1. *First second:* very little. The thin cloud is brushed, all streaks of one softness; the ground is one grey-beige.
2. *Five seconds:* the back wall's ribs and ledges keep too even a beat, and snow lies on them as white dashes. Cause: every unit of beds is drawn from one spread; real walls have a few great beds that rule the face, and fallen bays.
3. The scree at its foot is soft, streaked cones. Cause: no stones are drawn beyond 2.6 km, and the speckle there is too fine and too weak.
4. *Long look:* soft benches smear beside crisp blocks; pale pebbles of one size like confetti at the right; foreground stones too alike in colour and form, without clean breaks.

**B, wood** (96 %). The weakest of the three: things seen from two metres have more to get right.
1. *First second:* the pale trunk still reads as concrete. Lean, flutes, roots and a sunlit flank did not cure it: beech needs its silvery sheen, level creases and scars at true strength, and ours are too weak at this size. And all is evenly crisp, clean and saturated.
2. *Five seconds and longer:*
- Litter: too few outlines, stiff, matt, clean-edged; real litter is torn, layered, half rotted, with some sheen. We draw no gloss at all.
- Log: bark in ripples more than plates; bare wood without deep cracks or stain; a blunt end; moss of one colour with a hard rim.
- Fronds are combs, evenly spaced; the far slope loses its leaves beyond 52 m and turns to mounds.
- Litter gives way to bare mounds in the middle distance; summer-green saplings stand over autumn litter.
- Next to try: gloss on leaves, bark and wood (we have none anywhere); a dozen more leaf outlines with tears; fallen fronds; mixed moss that thins out.

**C, lake** (88 %)
1. *First second:* the cliff is pale, evenly ribbed and as crisp as the near trees. Same cause as A2; and no dark water stains large enough to see from there.
2. *Five seconds:* scree under the cliff is smooth mounds; trees are one narrow kind, evenly packed; clearings are felt.
3. The reflected gap of sky is a soft blue stain. Cause: waves too small to draw become a spread of slopes, so the reflection blurs where a real one breaks into slivers. Middle waves need their own form.
4. *Long look:* no dark damp band where stones leave the water; nets of light on the bed too faint; far shore a thin straight line; cloud as in A.

## 7. The walk

`valley-walk.mp4`: 72 frames, 24 a second, 4 m up the valley, 1280 x 720 (**below the 1600 asked for stills**), 16 samples a pixel. One build and one store of light serve all frames. MEASURED by `film.py`: mean light changes by at most 0.13 % a frame, and no frame stands out from its neighbours. It does not show detail arriving as one moves far; that is the page baker's test.

## 8. What to do next

1. **Open the photographs.** Allow the hosts, look at the 46 links in the sources file, measure them with `measure.py`, and set the camera curve and the colours by them. This is worth more than any further round done blind.
2. Colours as shares of substances, so that the parts answer in every band. The sheet in visible, near and thermal infrared that `COMMON.md` asks for is not made.
3. Address the kept light by the octree's bricks (patent note above), and move `rock.rs` and `contact.rs` into the page baker.
4. Join `rock.rs` with `rock-look`'s bodies for towers, caves and arches.

