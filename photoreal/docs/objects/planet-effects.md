# Planet effects: light between things, optics of air, ice and water, and what the wind carries

23 Dec 2026, job `planet-effects`. Code: `photoreal/tools/objects/planet-effects/`. Pictures and clips: branch `cloud/planet-effects-images`. Sources: `effects-rendering-review.md`, cited here as [R].

**Labels** as in `COMMON.md`. MEASURED: by our own programs, repeatable with the named command. COUNTED: operations counted by them. OURS: a choice. Nothing here has run on a graphics card; every cost is a count, never a time.

## 1. In short

1. **One way of lighting, chosen by measurement.** Light between things is stored at points fixed in the world, in cells whose size goes with their size on screen; a small mask on the screen adds contact. Against many paths of light it is off by @@SHORT.
2. **It does not flicker, by construction.** A stored point depends only on its cell, never on the eye's way there. The largest change of one place as the eye moves is 0.04 % a step (test); the ways that sample anew each frame change by 2 to 36 %.
3. **It does not leak.** In a shut room with walls 8 cm thick in full sun, the light inside is at worst 0.01 % of that outside (test). The first two versions leaked 29 % and 0.2 %.
4. **No effect has a switch.** A place has a state (temperature, damp, wind, snow, dust, hot rock, life). Haze, drifting snow, crystals, shimmer, spray, sparks, dust devils and the rest are laws of that state and are exactly nothing when their means are missing (test).
5. **Any number of suns, partly covered or not,** go through one list. Leaf dapples become crescents in an eclipse because shadow rays start from the part of the disc still seen.
6. **Everything loose rides the shared wind** (`planet-wind`, through the same `Breeze` that bends the trees).
7. **Not reached:** photographs beside ours (no photograph could be opened), any time on a card, and the faults of section 9.

## 2. What was used, what was changed

The sky is baked by `sky/` from `sky-light`, `planet-air` and `planet-clouds`; ice, drops and aurora tables come from `planet-air/phases.py` and `planet-aurora`; the sea and shore from `planet-ocean` through `coast/`; rivers, stones, snow and wood from `planet-rivers`, `ground-close` and `living-ground`; water optics from `planet-water`; wind from `planet-wind`. They are compiled in by path or called. None is copied.

| Changed in another folder | Why |
|---|---|
| `planet-rivers/src/stretch.rs`: `joints: None` in two places | the owner's newer `ground-close` has that field; now there is one `ground-close` |

| Found, for their owners | |
|---|---|
| `living-ground/draw/src/scene.rs`, `ground-close/src/scene.rs`, `Vol::pass` | gives 0 / 0 about once in 16 million rays (random number exactly 0 in an empty first cell). Guarded on our side |
| `planet-air/phases.py`, `_ice` | its threaded form does not compile in Numba 0.68; we compile the same function without threads |
| `ground-close`, `living-ground` | one number for the sky under a closed wood is ten times too bright (section 4). Any picture that still uses `engine=1` or `flat` light in shade is wrong by that |
| all | materials are stored as visible colour, so near infrared of rock and soil cannot be right yet (plan, 2.7) |

## 3. The light between things

### 3.1 The chosen way (`src/draw/light.rs`, `screen.rs`)

**Stored points.** Space is cut in cubes. The cube at a place has the side `max(0.25 m, 0.06 x distance)`, rounded to powers of two, two sizes blended, so a cell spans some 100 to 200 pixels. Only corners of cubes that hold something seen are made. Each looks along 128 even directions once and keeps nine numbers a colour: arriving light by direction, to second order.

- *What it sees* is lit by every lamp with its shadow, plus the light of points one size coarser, and these close the rest of the series by themselves: what stands round a point is taken to stand in that point's own mean light, `L = L0 / (1 - mean reflectance)`. No constant is fitted.
- *A point in the ground* or in a stone is moved out by the nearest way.
- *A point among leaves* is moved on to the nearest leaf. Gaps are brighter than leaves, and points in gaps made the wood 41 % too bright; this rule and contact bring it to @@FOREST.

**Reading.** Eight corners, weighed by nearness and by the face's own direction. A corner counts only if it is in sight: a short look from the face to the point, through the ground and stones, not through leaves (they are already in the point's light). If none is in sight, finer cells are asked, which can tell the two sides of a thin wall apart. If none answers, it is dark.

**Contact.** Things smaller than a cell shut out part of the sky and throw their own colour. A mask of 32 directions is filled from the depth picture in 2 slices of 6 steps each side, reaching 0.9 cell, then evened over 4 x 4 pixels of one surface.

*Each size is counted once*: over a cell by the points, under it by the mask. Where both see the same thing, about one cell wide, the result is up to 4 % too dark (snow, stones; MEASURED).

### 3.2 Error against cost

`sh bench.sh`. The same frame, @@POINTS places, against 576 paths of up to five turns each. Error: mean of |difference| over the mean of the true light there and in the whole view. *Step*: change of one place from frame to frame while the eye drifts 2 cm. *Traced*: rays a pixel in every frame. *Reads*: of maps or stored points.

@@BENCH

*Few rays and a filter* and *cascades* were given the true mean light of the view for their later bounces, which helps them. *Points in a grid* follow the published form: a box of cells round the eye, weighed by stored distances (Majercik and others 2019, [R]).

**Why the choice.** On open ground and in canyons several ways are equally right. They differ in what happens next: ways that trace each frame must smooth over time, which shows as settling, or flicker. Under trees all are poor, ours least. The world's own points cost nothing while nothing changes.

**Cells and rays** (`sweep` files):

@@SWEEP

### 3.3 Cost, counted

| At 3024 x 1890 | Reference | Default | Cheap, still right to the eye |
|---|---|---|---|
| Cells | 0.03 x distance | 0.06 | 0.12 |
| Stored light read at | every pixel | every second pixel each way | the same |
| Point reads a pixel | 16 | 4 | 4, one size only with a fixed pattern: 2 |
| Short looks a pixel (4 to 6 steps of the ground each) | 13.5 | 3.4 | 1.7 |
| Contact | 3 x 8, 48 reads | 2 x 6, 24 reads and 16 to even it | 2 x 4 at half size, 4 reads |
| Rays for new points, standing still | 0 | 0 | 0 |
| Rays for new points, walking 1.5 m/s at 60 frames | @@WALK | | |
| All points of a new view | @@NEWVIEW | | |
| Memory | @@MEM | | |

A point is 9 x 3 halves, its place in the cell and flags: 64 bytes. Making them all at once on arrival would be the dearest moment: spread over 30 frames, coarse sizes first, it is some @@ARRIVE rays a frame. A changing sun asks for all points again; at Earth's pace, half a degree in two minutes, that is under 1 % of them a frame. **The rays** go through the stored ground and plant cells by marching, as `light_at` does; no ray hardware.

### 3.4 Other light

| Light | How | State |
|---|---|---|
| Through leaves, petals | reflected and let through by their own numbers; both sides read the stored light | pigments of `living-ground` |
| Into snow, ice, thin rims | light enters a little way off, farther for blue; distances of `ground-close` | approximate |
| Dapples, crescents | shadow ray to a point of the disc still seen, limb darkening kept | exact in the mean; leaves in the live renderer use `many-suns` strips |
| Under water | `planet-rivers`' net of light on the bed | theirs |
| **Thrown up by water** on boulders and banks | sunlight mirrored by the ripples, counted where it lands on seven level sheets 2 cm to 3.6 m up; a face reads the sheet at its height, if the way to the water and from there to the sun is free. Blurred by the sun's own width | energy kept; one mirror only |
| Shafts | the mist is marched with a shadow ray to each lamp a step, 28 to 40 steps, and lit by the stored points | live: star depth and froxels of `sky-light` |
| Lava, seams | Planck at the surface's own temperature, crust by its age; stored points carry it to neighbours | seam pattern is a stand-in |
| Aurora, stars, dust light, airglow | in the dome or added to it, and so in the ground's light | airglow by `sky-light` |
| Lightning, open fire | **not made here**; `sky-light` has flashes in cloud | - |

### 3.5 Patents met

From [R], section 4; claims not read, this is no legal advice. **US 2021/0012562** (application) describes stored light points that keep distances and weigh by them. Our first version did. The chosen way keeps no distances and asks the ground instead; the old form stays in `bench.rs` for comparison only. **US 8,878,849** (horizon occlusion split in parts) should be read before contact ships. **US 11,367,241** and **US 11,830,125** (caustics by guided rays): ours traces none, it counts where a grid of mirrored rays lands. **US 11,315,310** (reuse of samples over space and time): not used.

## 4. Air, ice and water

Each row is a law of the state; the numbers and sources are in `src/state.rs`, `src/optics.rs` and [R].

| Effect | Cause in the model | Exact or not | Picture |
|---|---|---|---|
| Halo 22 and 46 degrees, side suns, level circle, lower arcs | plates lying flat (tilt 1.2 degrees), wobbling (4) and crystals turned every way, traced at each node's own index; cirrus depth or cold damp air near the ground | geometric optics. Test: ring at 22.2, side suns at 24 degrees across for a sun at 20. No columns lying level, so **no upper tangent arc** | `halo` |
| Pillar | the same table for a sun at 2.2 degrees | - | `pillar` |
| Rings and mother-of-pearl colour in thin cloud | even drops of 3 to 17 um by Mie; size grows from the torn edge inward, so colour follows the edge | optics exact; one scattering; sizes OURS | `cloudlets`, `under-moon-ring` |
| Glory, fog bow | the same table holds them | no picture here; `sky-light` has one | - |
| Mirage, shimmer | temperature falls as the logarithm of height over hot ground; rays bend by the index; swirls of `Cn2` carried by the wind | bending exact for the profile; swirl field approximate. Shown only by long lenses, as it should be | `mirage` |
| Green flash | bending by colour is **not** in our rays (one path for three colours) | not made | - |
| Bands of shadow at dusk | `sky-light` domes with the sun at -4 and -9 | theirs | `canyon-dusk` |
| Dust light, airglow, stars | elongation law; shells; counts by brightness | RECALLED fits | `night` |
| Aurora | `planet-aurora`, a dome, with its light on the snow | theirs | `aurora` |
| Night-shining cloud | 83 km up, lit where the sun's ray clears the ground, blue by grain size and ozone | pattern OURS; brightness a weak estimate | `night-cloud` |
| Glitter path, wet sheen | slopes too fine to draw become spread; a wet film darkens and smooths | - | `path`, `wet` |
| Sparkle | a fixed set of grains for each patch of surface, each with its tilt; patches of two sizes and cells of tilt blended | mean equals the smooth gloss; density OURS | `sparkle` |

## 5. What moves

A piece is a seed, a size, a weight and how it takes light. Where it is follows from its seed and the time, by the wind along its way: no memory between frames. It is drawn as a stroke as long as it moves while the shutter is open, covers its true share of the pixel, is lit by the lamps it can see and by the stored light, and is hidden by what stands nearer.

| Thing | Needs | Form |
|---|---|---|
| Grass, branches, leaves on trees | wind | `living-ground/sway.ts` |
| Drifting snow | friction speed over the threshold of that snow's age | loss by height from the flux, plus grains near the eye |
| Spray, spume | wind over some 8 m/s, breaking water | drops thrown from broken crests; streaks low over the sea |
| Sparks, fume | rock over some 1000 K | thrown from the hottest seams, cooling by glow and air |
| Ash, pollen, seeds, falling leaves | their source, dry air, wind | cells of air that move with the wind |
| Dust devil | ground 12 to 25 K over the air, dry dust, light wind | a turning wall of dust and a skirt |
| Rockfall, geyser | an event of the place | cloud growing with the root of time; column of drops and steam |
| Fireflies, glowing plankton | warmth, damp, night; torn water | flashes a third of a second long; 475 nm |

**Counts:** @@PIECES

## 6. Bands

`river-bands`: visible; near infrared, 1030, 860 and 750 nm shown as red, green, blue; thermal, 10 um, kelvin as grey. Leaves, water, snow and heat follow their own laws (`src/band.rs`): leaves bright, water nearly black, sunlit gravel warm, leaves near the air, water cool. **Rock and soil are EXTRAPOLATED** from their visible red. The thermal balance has no lag. Not made: ultraviolet, radio, X-ray.

*A change of band* redoes the light in the stored points (their hits can be kept: 128 x 8 bytes a point, or traced again) and nothing else. Places of points, contact, wind and pieces stay.

## 7. Tests

`cargo test --release`: 13 of our own beside the shared ones. An even sky gives pi; white ground under it vanishes; no light through walls; light does not depend on the eye's way; suns add; a moon cuts the disc; nothing without its means; red glow starts near 800 K; low rays turn up over hot ground and not without heat; stars sum to the sky; night cloud only in deep twilight; pieces return to their places; haloes stand where ice puts them.

## 8. Rounds

Drafts of every round are in `rounds/`.

@@ROUNDS

## 9. What still gives it away

@@AWAY

## 10. What must be built

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Distance | Depends on | Cheapest; better |
|---|---|---|---|---|---|---|---|---|
| Stored points | `light.rs`: `Field` | WGSL; a pool of points in the one octree, keyed by cell; a queue that makes the nearest first | pages, plant cells, light list; hash of the cell | section 3.3 | section 3.3 | all; beyond some 2 km the page's own openness | pages, `light_at` | one size with a pattern; two blended |
| Short look | `River::spot` | march of the page heights and stones, at most one cell long | pages | none | 4 to 6 steps | same | pages | every second pixel; every pixel |
| Contact | `screen.rs`: `touch` | compute pass on depth and normal | depth, normals, lit colour of this frame | 8 B a pixel | 24 + 16 reads | things over 2 pixels | patent check | half size; 3 x 8 |
| Mist and its sources | `shots.rs`: `causes` | the same laws written into `sky-light`'s froxels | state, wind page | froxels | their march | under 300 m | `sky-light` | - |
| State of a place | `state.rs` | filled from `ClimateMap`, weather and ground state instead of by hand | climate, `planet-wind` | none | per page | all | workers | - |
| Halo and drop tables | `py/tables.py` | made in the air worker; level columns | crystal mix, sun height | 720 x 1440 halves for one sun height, or 256 x 512: 0.8 MB | 1 read | sky, cold air | `sky-light` ice | ring only; all arcs |
| Light thrown up | `frame.rs`: `thrown` | a compute pass over the ripple map | ripple tiles, sun | 7 x 512^2 bytes, 1.8 MB | 1.8 M splats a frame, 2 reads and 2 looks a pixel near water | under 20 m from water | `planet-rivers` | 4 sheets, every second frame |
| Loose pieces | `blow.rs` | instanced strokes from a compute pass | wind page, state | 32 B a piece | @@PIECECOST | under 30 m | depth | no shadow ray; three |
| Sparkle | `frame.rs`: `glitter` | WGSL | page, grain size | none | up to 32 hashes a snow pixel in sun | under 60 m | - | one size; two |

**Build order:** stored points on open ground; contact; plant cells as blockers; mist sources; ripple light; pieces; tables; sparkle.

## Downloads to ask for

Listed and ranked in [R], section 6. First: the visibility bitmask paper (arXiv 2301.11376), then photographs of any kind to hold ours against.
