# The disc as a marched body: design

Code: `photoreal/tools/objects/disc-volume/`. Research behind it: `disc-rendering-review.md`. Labels: READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR.
Everything below is a CPU reference in Python. Nothing here runs in the renderer yet. Costs are counts, not timings, unless they say measured.

## 1. What it is

One function gives the density of the gas at a place and time. One loop walks the bent ray through it, front to back. One source law gives the
light. The same code, with other numbers, draws a disc round a 6.6e10 solar mass hole and one 1.3e5 GM/c^2 wide fed by a companion star.

| Piece | File | What it does |
|---|---|---|
| Motion and shift | `gas.py` | four-velocity (circular; free fall inside the last stable orbit), photon, g, clock rate. The only place that knows the spacetime |
| Pattern | `swirl.py` | sheared noise that lives and dies |
| Record | `model.py` | mass, rate, spin, size and feed to small tables by radius; colour table; light of the centre |
| March | `march.py` | density, baked light grid, shadow, the loop, straight legs far out |
| Feed | `feed.py` | companion star, stream, bulge, spray, spiral shocks, wind, debris of a torn star |
| Picture | `develop.py`, `sky.py` | glare, exposure, curve; lensed point stars |

## 2. Light

- **Shift.** Each sample has its own g from its own gas velocity. The colour table is a blackbody seen by three channels, read at gfT, because g^3 B(e/g, T) = B(e, gT). No colour is ever multiplied by a power of g.
- **Depth sets the source.** A surface that sends out w B(fT)(1-u+u mu)/(1-u/2) is the same as a body with source S = w B(fT)((1-u) + u tau)/(1-u/2), tau being the vertical depth above the point (DERIVED). A smooth disc returns the tested flat-disc light; lumps and gaps show what their own depth allows.
- **Centre lights the disc.** A table holds the mean light of the inner disc as seen from above the outer disc along bent rays. It is cut by a shadow found from four places on the centre, so shadows have soft edges. With mu0 the slant and tau the depth, the mean light in a grey body is F0/4pi [2 mu0 + 3 mu0^2 (1 - exp(-tau/mu0)) + exp(-tau/mu0)] (DERIVED, two-stream). Free electrons scatter 45% (PRIOR); below about 7000 K hydrogen takes them back and the gas only absorbs, so the outer disc glows in its own colour instead of turning grey.
- **Unresolved detail keeps its light.** Hot spots smaller than a pixel are averaged with the local slope of brightness against temperature. Without this the disc got 22% fainter when the pixel doubled; now 3%.
- **Time.** Every sample is taken at its own earlier time. Clock rate against flat path length is smooth, so pieces of ray can be long: 8 knots a ray give the clock to about 1 GM/c^3 (median 0.5) and radius to 3e-4.

**One side brighter: checked on one line through the hole** (`sided.py`: smooth flat disc, 74 deg from face-on, all light, no noise):

| r, GM/c^2 | g left, right | Left over right, rendered | g^4 ratio | Eye light |
|---|---|---|---|---|
| 6 | 1.283, 0.509 | 40.18 | 40.07 | 231 |
| 10 | 1.249, 0.636 | 14.85 | 14.93 | 80 |
| 20 | 1.191, 0.755 | 6.18 | 6.17 | 63 |

Eye light is far more one-sided than all light, because this disc's peak lies in the infrared. The film curve hides most of this in a developed picture, as it does in a photograph.

**How the shift is split** (a convention; only the total can be measured): "clocks only" uses g = 1/u^t, "motion only" uses u^t/(emitted/seen). Their product is the full g.

**What makes the outer gas glow** (third round of work). It was brown for three physical reasons, none of them colour:

| Cause | Before | Now |
|---|---|---|
| Heat scatter held the mean of T^4, so the *median* gas sat at 0.46 of the design temperature. Eye light falls off steeply there | spread of ln T 0.62 everywhere | 0.50 inside 10 GM/c^2, falling to 0.22 outside 40 (`sig_t`; the outer value is a choice, deep dull gas has time to even out) |
| Temperature falling as r^-3/4 | as Page and Thorne | a wind takes gas off on the way in, so inflow outside 12 GM/c^2 grows as r^0.6 and T falls as r^-0.6 (`loss`). Microlensing of 15 quasars gives slopes of 0.37 to 0.56 (Cornachione & Morgan 2020, SECONDHAND, from a search extract); other samples disagree, some steeper than 3/4 |
| Cool gas as opaque as hot gas, so dark skins hid the glow below | one opacity | opacity follows temperature (`kap`): electrons go below about 6000 K, 10% is left near 3000 K, dust brings it back threefold below about 1500 K. Shape PRIOR, depth of the gap softened: gas this thin would be clearer still. In the hero nothing inside the rim is cold enough for dust, so no dust is seen |

The hero record is now 6.6e10 solar masses at 0.09% of Eddington, 6500 K at most (3300 at r = 20, 1900 at 60). **This is a stretch**: below about 1% real flows are expected to turn hot and thin near the
hole, which would remove the bright centre. A heavier hole does the same without the stretch, but none so heavy is known.

**The photon ring comes from the mass flow.** Gas falling inside the last stable orbit has depth 2 (lam/eta) / (r u^r) (DERIVED): 0.06 at r = 3 round a still hole at 0.2%
of Eddington. It was drawn opaque before and hid the ring. Two rings now stand clear, with bent stars in the gap: 5.26 to 5.34 GM/c^2 (light bent half way round,
seen from 80 deg) and a far thinner one at 5.185, where theory gives 5.191 for that eye (tested). Near Eddington the falling gas is opaque and the ring is hidden, as it should be.

## 3. Shape

- **Height.** Radiation holds the inner disc up to H = (3/2)(lambda/eta) GM/c^2 (DERIVED, agrees with the brief), only 0.012 GM/c^2 for the hero. Simulated discs turn opaque much higher, held by magnetic pressure: height/radius 0.11, 0.19, 0.31, 0.43, 0.55 at 1, 3, 10, 30, 100% of Eddington (Schnittman et al. 2013, READ). `model.py` follows a slow power law through those. The hero uses 0.10 at 0.09%, thicker than that law, which was not measured so low.
- **Skin.** Even density in the body, an exponential skin, then a steeper Gaussian fall higher up, with a scale height that varies with the turbulence. No cut: the gas is thinner by e^-15 where the code stops looking. Heights are set so that a smooth disc turns opaque at the height above.
- **The outer edge.** There is no wall. Beyond some tens to hundreds of GM/c^2 discs of the heaviest holes are held together by their own gravity and should break into lumps (PRIOR; not re-read for this radius). So the rim thins, sinks and is torn by the turbulence itself. Where exactly is not known; 66 GM/c^2 is a choice. In a binary the edge is the tidal limit, which is known.
- **Pattern.** Patches in (ln r, azimuth, height), 8 octaves, born sheared, then sheared by the real orbital rate, dead after 0.6 of a local orbit. Rare values beyond 3 sigma are held near 3. Two generations in two rings overlap, with weights whose squares add to one. So it needs no history, never winds up and never pulses. Density is log-normal, contrast growing with height. Heat goes to thin sheets and to thin columns.

Measured on the hero at r = 20 (`stats.py`), Z being the height where it turns opaque:

| | Ours | Published |
|---|---|---|
| Density length along, across (midplane) | 5.5, 0.43 Z | 3, 0.38 H (Beckwith et al. 2011, READ) |
| Tilt from the orbit | 11 deg, 12 at the photosphere | 9 deg density, 15 to 18 deg field (same; Davis et al. 2010) |
| Azimuth reach | 31 deg, 14 at the photosphere | 25 deg lumps (Schnittman et al. 2006, READ) |
| Midplane contrast | 0.17 rms | at most 2 between high and low (Hirose et al. 2009, READ) |
| Contrast at the photosphere | 3.3 rms | 10 times each way (Blaes et al. 2007, READ) |
| Life | 0.6 orbit | 0.3 orbit for lumps, 0.05 to 0.5 for turbulence |

Ours is longer along the orbit than the first source and lives longer than the third.

**What lights the outer gas** (middle view, share of eye light; measured on the earlier, hotter record at 0.6% of Eddington and not repeated):

| r, GM/c^2 | 8-15 | 15-25 | 25-35 | 35-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|
| Its own heat | 95% | 67% | 31% | 26% | 38% | 40% |
| Heat taken from the centre's light and given out again | 5% | 33% | 69% | 74% | 62% | 60% |
| Scattered light | 0 | 0 | 0 | 0 | 0 | 0 |

So nothing is lit like a cloud, but much of the outer glow is second-hand heat. Shares of heat itself are more even, since eye light rises very steeply
with temperature here. Half of that warming is taken to come from lit gas about one height away, which softens lit tops (the half is PRIOR).

## 4. Feeds: one system from 8 to 6.6e10 solar masses

Taken from `compact-look/feed.py`, rescaled and put into this density function: the spiral shocks, the bulge and spray where the stream lands, the
strands of the stream, the Roche-shaped companion, the idea of a rim moved by the turbulence, relief lit from the centre, and a wind that only
scatters. Changed: its flat straight rays became the bent path plus straight legs; its slope-based relief became real shadows; its grey light became
per-sample shifts; its spiral grooves (all one width) became patches of mixed age and scale.

A torn star uses the same stream on a near-parabola. Its disc is drawn round, though simulations give eccentric discs (0.6 to 0.9): not done.

## 5. Cost

Same rays, against a fine march of 1378 samples; hero view, 320 px wide, error = rms of ln(brightness) after a 3x3 mean. Measured counts.

| Setting | Gas samples a ray | Knots a ray | Error | Mean shift |
|---|---|---|---|---|
| used for the sheets | 424 | 15 | 0.02 | +0.6% |
| coarser | 277 | 15 | 0.05 | +1% |
| coarse | 187 | 15 | 0.14 | +1% |
| coarser still | 144 | 15 | 0.28 | -2% |
| cheapest | 116 | 15 | 0.46 | -8% |
| 7 knots a ray | 424 | 7 | 0.16 | 0 |
| 5 octaves instead of 8 | 424 | 15 | 0.17 | -8% |
| 3 octaves | 424 | 15 | 0.60 | -31% |
| baked grid only | 439 | 15 | 1.97 | -81% |

By eye "coarse" still looks right; its error is grain, which a denoiser removes. "Cheapest" does not.

**A baked density grid alone is not good enough.** With 224 x 768 x 64 cells the edges turn to teeth, because the sheared pattern crosses the cells at a
slant, and most of the light is lost. The grid is right for shadows and depth, which are smooth, not for the gas itself.

**What closes most of the gap: leap, and store the pattern** (`stored.py`, measured). Crops at the pixel size of a 1600 px picture, on lit gas in the
hero view, against the plain march on the same rays:

| | Samples a ray | of them only leaps | Error, pixel by pixel | Mean light |
|---|---|---|---|---|
| plain march | 352 | 0 | - | - |
| leaping | 183 | 39 | 0.06 | 0 |
| leaping, coarser steps | 116 | 35 | 0.17 | +1% |
| pattern stored, no leaping | 352 | 0 | 0.78 | +4% |
| stored and leaping | 182 | 39 | 0.78 | +4% |
| **stored, leaping, coarser** | **114** | 35 | 0.82 | +3% |

Near view, whole frame: leaping alone 311 to 146 samples, error 0.02, no light lost. For the stored pattern there see the points below.

- *Leap.* From the depth grid keep, for each (radius, azimuth) and face, the greatest height with gas, widened by one leap. Above it a ray jumps 0.8 of the way down. Without the widening, black pits appear beside tall lanes.
- *Store.* The four coarse octaves of the present moment go into one map: 9 heights x 512 radii x 512 azimuths x 4 channels, 9.4 MB at 8 bits. The four fine octaves are added at each sample from the repeating texture. The large error is not loss: lumps sit slightly elsewhere between stored heights. By eye it is the same disc, a little rounder in its strands.
- *Slant the map.* Its columns must lie along the mean arm (azimuth + 5 ln r). With straight columns saw teeth come back.
- *Turn it back for light delay.* The map is of one moment; each sample turns it by orbital rate x delay. Leaving this out moves everything (error 1.6, light -42%).
- *Say how much is too fine to see.* That share feeds the light of unseen hot spots. Read off the map it came out at 0.22 where the truth is 0.37, and light was lost. It now comes from a table of 12 numbers by filter size.
- *Lay each cell at the moment its own light left* (`store(eye=...)`). Near the hole gas is remade within about 45 GM/c^3, as long as light needs to cross; a map of one moment shows other gas there (likeness 0.13 at r = 4 to 7 with a delay of 30).
- **Light kept, whole near view, four moments: 1.02 +- 0.03 of the plain march** (`stored_total.py`). Single moments range from 0.93 to 1.09. The -22% reported before came from this fault and from the way it was judged: a small crop, on pixels lit in the reference. Any slightly different pattern looks darker there; the same crop still reads -33%.
- One height only (a flat map, as a sheet or a relief would use) gives error 1.4: walls and overhangs smear into columns.

**Fewer rays, filled in along the streaks** (`fill.py`, 640 px, measured; same rays; error after a 3x3 mean, against every pixel at full quality).

| Rays | Mid: error, light | Near: error, light |
|---|---|---|
| every pixel, coarser steps | 0.06, -3% | 0.14, -1% |
| 1 in 2, streaks | 0.10, -4% | 0.15, -1% |
| 1 in 4, round Gaussian | 0.19, -5% | 0.19, -2% |
| **1 in 4, streaks** | **0.16, -4%** | **0.17, -2%** |
| 1 in 8, round Gaussian | 0.30, -2% | 0.26, -3% |
| **1 in 8, streaks** | **0.25, -1%** | **0.22, -2%** |
| cheap march of the baked grid as a guide | 1.05, -60% | 1.31, -27% |

By eye 1 in 4 is the same picture; 1 in 8 is a little brushed. The Gaussian is stretched up to 2.2 times along the local streak, found from the sparse rays themselves. A guide march
brought nothing, because its detail is wrong. Averaging must be done in light, not in logarithms, which lost 10 to 17%. In motion, with other pixels each frame, this is not tested.

**Against 8 ms for a disc filling 3024 x 1890.** This takes the budget of the sibling job `cloud/object-speed`, whose card speeds are assumptions, not
timings: 4e12 operations and 1.07e11 texture reads a second.

| Stage | Reads | Operations |
|---|---|---|
| Lay the map, once a frame | 2.4e6 cells x 8 = 1.9e7, 0.2 ms | small |
| Refresh depth, shadow and top maps, 1/60 a frame | 0.3 ms | |
| One ray: 79 full samples x 12, 35 leaps x 1 | about 980 | about 40,000, of them 4,000 for bending |
| All pixels, a ray each | 52 ms | 57 ms |
| A ray for every 4 pixels | 13 ms | 14 ms |
| A ray for every 8 pixels | 7 ms | 7 ms |
| Fill along streaks, all pixels: about 20 rays read, 10 for the direction | 1.6 ms | 0.7 ms |

So **a ray per pixel does not fit, by about seven times.** One ray for every 8 pixels a frame, with the temporal reuse and denoiser that the march
already has, only just fits on paper (about 9 ms with the fill, 8 without; a ray for every 4 about 15). When the disc covers a tenth of the view, every pixel can have its ray. No time on a real card has been measured, and the
counts per sample (12 reads, 450 operations) are my own count of this code, not a compiled shader.

The sibling job's layer method finds the top in closed form and takes 29 reads and about 2,500 operations a pixel, 13 to 30 times less than this. It can,
because it draws one height per place: no overhangs, no gaps seen through, no separate depth of torn sheets. A sound split: its layer for the middle
distance, this march when the camera is close enough to see depth between sheets, the thin sheet beyond. All three read the same record and, now that
the pattern is stored, the same map. The hand-over between the layer and the march is not built or tested.

**Far away.** When H is under a pixel, the sheet takes over: same record, same surface law, same shift, one crossing. The thin-limit test is the hand-over
test: shift within 0.4%, light within 1%. The blend itself, and a check that it does not pop, are not built.

## 6. What we must build

One pipeline: the bent path pass gives pieces of ray; the one volume march samples local media along them; the disc is one such medium.
No second tree: the disc is one entry in the one octree, a node with a bound (torus of height 1.5 Z) and a record index.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Distances | Needs | Cheapest, then better |
|---|---|---|---|---|---|---|---|---|
| Bent path as knots | `tools/objects/lensing-system/path.py` `trace`; WGSL lens is only `sky-and-lensing/lens-model.wgsl` | WGSL port with curved pieces kept | mass, spin | 8 knots x 48 B a ray, in the pass | about 8 Taylor steps, 2 to 4 k ops | hole over about 2 px | lensing system | straight ray outside 600 GM/c^2; full knots |
| March over knots | `dust-volume-march.wgsl:466` `main`, straight rays, camera-space froxels | local position, direction and g along a curved piece | knots | - | one cubic, about 60 ops a sample | near, middle | path | one loop, "local medium" branch |
| Disc record | `model.py` `Disc` | Rust/TS version, buffer layout | m, rate, spin, size, feed, seed | 512 x 6 floats = 12 KB a disc | once per disc, CPU | all | units, disc-elements table | shared unit-free tables by spin |
| Surface law and colour | `model.py` `channel`, `law`; `spectra.wgsl` | blackbody LUT per band; f16 textures | band set | 2048 x 3 + 24 x 160 x 3 | 2 fetches | all | band colours | one LUT per band set |
| Moving pattern | `swirl.py`; `bake-turbulence-3d.wgsl` | repeating 3D texture holding 4 octaves of rounded, ridge and coarse fields | seed | 128^3 x 4 x 8 bit = 8 MB, shared by all discs | 4 to 8 fetches | near, middle | - | 2 patches, 4 octaves; 4 patches, 8 octaves |
| Stored moment and top map | `march.py` `lay`, `levels`, `tops` | compute pass each frame | pattern, record, time | 9 x 512 x 512 x 4 x 8 bit = 9.4 MB, a third more with smaller sizes; top 0.3 MB | 0.2 ms by count | near, middle | pattern | 5 heights; 9 heights |
| Depth and shadow grid | `march.py` `bake`, `shadow` | compute pass, refreshed a slice at a time | record, time | 224 x 768 x 64 x 2 x 16 bit = 44 MB; half size 5.5 MB | full refresh about 1.1e7 cells x 200 steps, so spread over 60 frames | near, middle | pattern | quarter grid; full |
| Light of the centre | `model.py` `self_light` | background job | record | 22 x 14 x 3 | some seconds in Python, once a disc (17 s measured on two shared threads) | near, middle | path | as is |
| Companion, stream, wind | `feed.py` | WGSL; stream as a distance to a stored curve | masses, period, seed | 420 x 6 floats | stream: about 80 distance tests, so bound it | near, middle | stars-close surface | bulge and shocks only; all |
| Thin sheet | `compact-objects/disc.py`; `disc-elements` | WGSL, the blend with the march | record | - | 1 to 3 crossings | far | path | as is |
| Point light | - | total light by angle, table of 16 inclinations x bands | record | 1 KB | 1 fetch | very far | sheet | as is |
| Glare and curve | `telescope*.wgsl`, `film.wgsl`, `halation.wgsl` | the hue-keeping curve as an option | exposure | exists | exists | all | - | as is |

Order: path knots; record and colour; march with smooth disc (pass the thin and slab tests); pattern texture; stored moment and leaping; depth and shadow; sheet
hand-over; feeds; refresh budget and denoiser guides (first-surface radius, height and motion of the gas, not of the pixel).

Portable WGSL only: no 64-bit, no subgroups needed. Time must be wrapped by patch clock on the CPU, since 32-bit time loses the phase.

## 7. Not physical, or not known

- White is plain daylight. Ratios between the channels are raised to the power 1.5 in the darker tones (`deep`), as the colour couplers of film do: neutral light stays neutral, orange goes deeper. `deep=1` gives colours as computed: the same hues, more copper than fire. The earlier lift in Oklab turned every orange into one amber (shown hue 33 to 34 at every radius) and is gone. Hot discs and feeds use `deep=1`, the feeds also part of an automatic white balance (`white`).
- X-ray pictures (`band='xeye'`) divide every photon's energy by 1000, so 1.8 to 3.1 keV falls on the eye's range. Exact for a blackbody.
- Glare is 1% of the light, less than an ordinary lens has (10 to 15%), and a soft toe takes the faintest light to black, so that the hole reads black. `a=.1, toe=0` gives the ordinary lens, and then the hole fills with haze.
- The star field is lifted far above its true level beside such a disc (`sky_ev`): a real exposure would show no stars.
- The pattern imitates measured statistics. It is not a solved flow, so arms do not push gas about.
- Gas off the midplane turns at the rate of the plane below it. Turbulent speeds do not enter the shift.
- The corona is a thin scattering haze. Its X-rays are not modelled.
- Companion discs: opacity is grey, and shocks, bulge, spray and wind are shapes, not solutions.
- The disc fed by a star keeps its column falling only as r^-0.25 (`thin`), a round number that keeps it opaque to its edge as such discs are, not a solved structure.

## 8. The ten target features, judged on the 1600 px pictures

| Feature | arc | mid | near | far |
|---|---|---|---|---|
| Relief | yes | yes | yes | hardly, as it should |
| Short arcs at many scales | yes, drawn out into lines at the top by the lens | yes | yes, soft along the streaks | yes |
| Dark lanes | yes | yes | yes | yes |
| Light from inside | yes | yes | yes | yes |
| Colour change | white, gold, orange | white to deep orange | white, gold, brown | white to dark red |
| One side brighter | yes | yes | yes | yes |
| Lit outer gas | small disc, little of it | yes | - | yes |
| Soft ends | yes | yes | - | yes |
| Glare | slight, by choice | slight | slight | slight |
| Haze and loops | haze only | haze only | haze only | no |

Checked besides: the hole is at display level 0 to 2; two photon rings where theory puts them; stars bent, with their crowd between the ring and the disc; raised 30 times no
cells, seams or false rings (`sheets.py OUT raise`), but for one cut (item 9 below). That test found saw teeth on the near rim: steps outside the disc overshot into it. Cured, and tested.

**In motion** (two clips, 120 frames, 960 px, one ray a pixel). Turning: the mean level of the picture moves by at most 0.1 of 255 between frames; the three largest local jumps
were looked at and are dark lanes sweeping round the hole. No popping, no pulse, no visible change-over of patches. Fine shimmer in the dark front lanes is grain. Camera once round: the
same body from every side, bright always on the side that comes towards us, and it closes on itself.

Compared with published work: pictures could not be opened, since the sites of NASA, arXiv and others are outside this machine's network. The comparison rests on
the text of the review, on measured statistics (section 3) and on the exact values in the tests.

## 9. What still gives it away

1. **Streaks are soft along their length.** Shear draws every patch out, and nothing breaks the long strands. Real turbulence would cut them. Most visible in the near view. Next: a second, short-lived fine field born unsheared on top.
2. **The top of the arch looks like the grooves of a record.** The lens squeezes the far side, and strands all run along the orbit. More tilt between strands, or eddies that cross them, would break it.
3. **Pale grey mist with fine speckle** where thin gas scatters the white centre (near view, right side; low view of the full disc). True in kind, but it looks like cloud. More rays or a denoiser; perhaps less haze.
4. **The rim ends in a few long arms.** Better than before, but on the right of the far view one arm stands alone.
5. **Hot discs look like cloud decks**, in X-rays and round 1e8 solar masses: light scattered by free electrons really is white and shadowless, and the pattern has no shocks or hot spots to break it.
6. **No loops, plumes, corona flares or wind in the main disc.** Simulations show them; here there is only haze.
7. **The torn star's disc is round and flatly lit**; simulations give a lopsided one. Its stream and the spray of the companion disc look like smoke, without inner structure.
8. **The hero is a stretch**: 0.09% of Eddington for the colour. Real flows that faint should lose their bright centre.
9. **Raised 30 times, the far view ends in a faint straight cut at its left tip.** The march stops at 1.5 disc radii, where the soft rim still holds a trace of gas. Not visible in the picture. Next: let the outer limit follow `soft`, or fade the gas to nothing before it.
10. **Grain in motion** with one ray a pixel, in the dark lanes in front. More rays, or the renderer's own reuse of earlier frames.
