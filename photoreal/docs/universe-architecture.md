# One universe: the architecture of the live renderer

Status: 23 December 2026. A design; no code was changed. Paths are relative to the repository. It replaces the single-galaxy engine; it does not sit beside it. It also corrects the planet plan (`planet-architecture.md`); section 17 lists how.

How numbers are marked: MEASURED (and where), COUNTED (from code or formats), DERIVED (worked out here), TARGET (what a step must meet). **Every millisecond that is not marked MEASURED is a target or an estimate.**

## 0. In short

1. **There is one scene.** A frame is `camera + clock + seed + edits`. A preset, an open editor, a merger, the Milky Way and a studio shot are all entries in, or edits of, that one universe.
2. **One octree.** Its top is the cosmic lattice (512/2^b comoving Mpc), held by the CPU. Its lower part is one subtree per galaxy, star system and body, held in the GPU pool. Same addresses, one residency, one owner of memory.
3. **A galaxy has four rungs:** part of the mean light, sprite, page, inside. The "coarse march" and the "full march" are one rung, a page whose resolution follows the galaxy's size on screen.
4. **Size and light on screen choose the rung, never distance.** One knob sets the error allowed everywhere, from far galaxies to pebbles.
5. **One time rule covers all three clocks:** `eta(X) = eta_now - s |X - O|`.
6. **One speed rule covers all scales:** speed is a rate times the distance to what is near. A planned flight from a pebble 2 cm away to first light is about 70 e-folds, so about 70 s at one e-fold a second (DERIVED).
7. **Order:** one galaxy through the new path must match today's pictures, then the old path goes, then the second galaxy.
8. **Hardest parts:** building a galaxy's GPU data one at a time and cheaply; hundreds of different small galaxies in a deep field; making tiles fast enough at top speed.

## 1. State and ownership

```ts
interface Universe { seed: Name; clock: Clock; edits: Edit[] }        // saved
interface Clock    { etaNow: number; s: number; origin: 'camera' | FramePosition; rate: number }
interface Edit     { id: string; at: Address | FramePosition; set: DeepPartial<GalaxyRecord | BodyRecord>; hide?: boolean }
interface View     { camera: CameraState; obs: ObsState; only?: Address[] }   // only = filter on what is drawn
```

| Today | Becomes |
|---|---|
| Preset galaxy | An edit placed in a void, camera beside it, `only` set to its address |
| Editor open | An edit laid over the named galaxy; closing keeps or drops it |
| Merger | A pair node in the catalogue, two galaxies with a shared orbit and their own histories |
| Milky Way | A named galaxy with measured numbers (an edit shipped with the default universe), its measured stars and local gas bound to it |
| M31, M33, LMC, M51, NGC 4565, M106 | The same, placed at their measured directions and distances around it |
| Earth-based observing | The camera at the Sun with a long lens. Foreground stars and cirrus are the Milky Way's own |
| "Surprise" | Pick a named galaxy by the census's `interest` weight and fly there |

`only` is applied where lists are made (residency and sprites). No shader knows about it.

**Who owns what**

| Thing | Owner | Never does |
|---|---|---|
| Names, addresses, haloes, records | Catalogue workers (CPU) | Know about pixels, except the flux cut it is given |
| Which galaxies exist on the GPU, and at which rung | The one residency, main thread | Make records |
| Slots, pages, bricks, sprites, tiles | The one allocator | Choose what to load |
| Time of a place | `clock.ts` | Appear anywhere else |
| Frames and origin | `rosse-core/frames.ts` | Flatten a position into one number |
| Order of light along a ray | The composer | March |

**Address and name.** `Address = { level, cell[3], path[] }`: the halo's lattice level and cell, then satellite, star cell, star, body, page. `Name` is its 64-bit hash, used for chance only. The hash cannot be inverted, so the address always travels with it. The name comes from the last patch of the main line (`root` in `early-universe`'s `web.py`), so finer levels do not rename a galaxy.

**One address space.** Lattice level 9 has 1 comoving Mpc cells, the same as the universe frame's cells today. Tile, octree node, frame cell and seed therefore share integers, once the frame's cells are declared comoving. Galaxy frames and everything below stay in physical lengths.

## 2. The path of one galaxy

```
cosmic tile -> halo -> address, name -> record at the time seen -> sprite entry
                                                 |-> (large enough) slot -> bricks -> page -> composer -> pixel
                                                 |-> (camera inside) slot -> live near part + shells -> composer
```

| Rung | Used when (e = 1, see 8.1) | Held | Light comes from |
|---|---|---|---|
| **Mean light** | Below the flux cut | A table by age, band and cut, times web density | Integral of the same record law below the cut |
| **Sprite** | Half-light diameter under about 8 px. A point is a sprite narrower than the telescope's spot | 64 B | Record |
| **Page** | From 5 to 8 px up to filling the screen, camera outside | Light and transmission; 1 depth plane under 64 px, 2 under 256, 4 above | The march, at the page's resolution |
| **Inside** | Camera in the disc or halo | Near part each frame plus depth shells; stars as points | The march |

From outside, no galaxy is marched live for each frame. The march fills pages; the "raw" view asks for a new page at full size every frame, through the same code.

**A galaxy without gas, dust or arms stays a sprite at any size** until its stars resolve: three sums of Gaussians hold its profile to 2 % (census). The rule is the error, not the size. Most cluster galaxies are of this kind.

**Keeping light and colour across a switch**

- **Sprite to page.** Both are drawn over 5 to 8 px with weights that sum to 1. The page is right for the direction; the record's `seen` is an **average over all directions** (`census/galaxy.ts`), and `sprite(g, cosTilt)` uses tilt for shape only. An edge-on dusty disc would step in brightness and colour. The sprite therefore needs a tilt law: the record's own dust depth through a slab at that tilt, scaled so that its average over directions is `seen`.
- What remains between page and sprite (census: 1 % in light, 0.03 mag in g - r, 15 % in dust, MEASURED on a software GPU) is taken as one ratio per channel, applied to the page at 8 px and faded to 1 by 60 px.
- **Mean to sprite.** An entry's weight rises smoothly over a factor 2 in flux at the cut. The mean table uses the same weight, so nothing is counted twice.
- **Outside to inside.** Page and shells share one filler. The page goes on being drawn until the first shells are complete.
- **Knots and arms** in the sprite come from the record's seeded shape, as `field_profile` does now, so a page sharpens a picture that is already right.

**The no-pop rule.** A higher rung is shown only when it is both wanted **and ready**. Every lower rung can be drawn at any size. Being late costs sharpness, never a hole or a jump.

**The ladder "mean light, Gaussian record, portrait card, march" put to the test**

A portrait card and a galaxy's page are the same thing at two sizes, so this is the ladder above. What the tests changed:

| Test | Result | Rule |
|---|---|---|
| **Tilt in a fly-past** | A galaxy passing by turns by exactly the angle it moves on the sky. Eight degrees is 363 px with a 40 degree lens, so crossing the screen uses about 8 cards (DERIVED). 300 galaxies crossing in a second need about 42 cards a frame; 3 ms of march pays for 20 to 35 | A card out of its range fades to its **sprite, whose tilt is always exact**. It becomes softer, never wrong. At that speed the streak is 50 px a frame, wider than most of what is lost |
| **Growth and depth** | A flat card has no parallax | Two planes over 64 px, four over 256. An object-speed card (one plane) serves below 64 |
| **Bands and view modes** | Light cannot be stored band-free: dust mixes stars and depth | Cards hold the three channels shown. On a band change sprites change at once, being made from properties; cards are remade largest first, and the picture switches when those over 64 px are ready. About 1000 small ones take 0.4 to 0.7 s at 3 ms a frame, faster if the switch may take more. In the dark matter view no card is used: columns are closed formulas |
| **Thousands in a cluster** | From 2 Mpc a 10 kpc galaxy is 13 px, so hundreds pass 8 px. Most have no gas and stay sprites. The rest share one draw, sorted by distance | No count in any shader. The atlas is the only limit, and when it is full the smallest go back to sprites |
| **Two that interpenetrate** | Two cards cannot be sorted | They share one page: one march over a group list |
| **Making a card needs the whole galaxy** | Its map, light and stars must exist first; today 512^2 maps for any size | Slots built at the card's size (below). **This, not the cards, is the bottleneck** |

**No arrays of four.** The visible galaxies are a storage buffer of any length, and each tile holds a list of slot numbers. A page march reads one galaxy, so it needs no per-galaxy array. A group march loops over its list at each step and sums, with no array and no drop. Orientation is a full rotation from the record; `RigidMap` already takes one, only the scene builder limits it to one axis.

**Asking ahead.** The camera is predicted 0.25, 0.5, 1, 2 and 4 s ahead (turn, zoom and speed). `VtResidency.select` runs on those eyes too. Records are asked at 4 s, slots at 2 s, pages at 1 s. In a planned flight the whole path is known and asked for in order.

**Slots.** Today one scene is rebuilt whole. A slot must be built alone, at a chosen size: gas maps of 512^2 for a galaxy that fills the screen, 64^2 for one of 20 px (5.6 MB against 0.09 MB for two layers with mips, COUNTED). Without that, a deep field is out of reach. **The time to build one slot is unknown and is the first thing step U1 must report.**

## 3. Finding the sky

1. **Reach.** Each halo mass step has a largest possible brightness, so at a given flux cut each lattice level has a largest distance. In far infrared and sub-millimetre bands light hardly fades with redshift; there the count, not the reach, sets the limit.
2. **Walk.** From the top of the octree, a node is opened only if it meets the view cone, the clock's light cone and its level's reach. A node stores the largest flux inside it and the box its haloes really occupy, since they move away from their lattice place.
3. **Flux cut.** One number for the frame, set so that about 100,000 entries are in view (TARGET). It changes slowly, and rises with speed.
4. **The rest** is the mean light table, times web density, so clusters and voids remain visible in it.

| Kept while moving | Refreshed |
|---|---|
| Tiles, addresses, records | Camera-relative place, size, tilt, shift: every frame, in the shader |
| Sprites, as a lattice cell plus an offset | Entries near the cut or the cone's edge, a fixed number a frame |
| Pages, while within about 8 degrees of turn and 0.15 in log scale either side of the pose they were made for | Mean light: when age or band changes |

**Records at two times.** A record is asked at fixed time knots (about 40 over cosmic history), and light is interpolated between them. Nothing then steps with time and the per-time tables are shared.

**Rate.** A record takes 28 us at z = 0 and 8 us at z = 8 (MEASURED, census). At two knots, 100,000 entries take 1.6 to 5.6 s of one core, or 0.4 to 1.4 s on four (DERIVED). That is fine for loading and slow flight. It is too slow for a turn into an unseen sky, so entries are found for the whole sphere at a brighter cut and the view cone only deepens it.

**Which levels** (`early-universe`, COUNTED there): level 7 to 1000 Mpc, about 500 tiles; level 9 to 130 Mpc, level 11 to 32 Mpc and level 13 to 8 Mpc, about 70 each.

## 4. Coordinates through expansion

Space is flat, so one line does most of the work. For a place X at comoving separation `d` from the camera:

```
eta(X)  = eta_now - s |X - O|              the only place a clock mode appears
a       = a(eta(X)),  a_cam = a(eta(X_cam))
draw at distance  d * a                    angular size follows, including its growth past z = 1.6
q       = min(1, a / a_cam)                shift factor
I(nu)   = q^3 * I_rest(nu / q)             dimming and band shift together (I/nu^3 is constant)
```

| Clock | s | O | Behaviour |
|---|---|---|---|
| One now everywhere | 0 | - | No shift. Sprites run to the flux cut; the background stays the one seen from home, or an endless static sky would be infinitely bright |
| Light delay, clock running | 1 | camera | Things age as you approach. First light can never be reached; the interface says so |
| Light delay, clock stopped | 1 | home | Every place keeps one age. Flying out is going back in time |

`s` may slide, so changing mode is smooth.

**Checks on the rule**

- Home, looking at z = 1.6: a 10 kpc length has its smallest angle, at 1792 Mpc (DERIVED).
- Stopped clock, camera 300 Mpc from first light: z there is 386, sky 1054 K (DERIVED; the CMB branch has 1050 K). At home, 2.7 K.
- Arriving at a galaxy, `a = a_cam`, so q = 1. A galaxy at z = 8 is drawn at full brightness beside it, not dimmed by 9^4.
- Looking back toward home with the clock stopped, `a > a_cam` and the plain rule would give blueshift, up to 6561 times brighter from z = 8. No real observer sees that. **`q` is held at 1.** The picture there is the frozen world at rest.

**One cosmology.** There are four today: `deep-field.ts`, `scene/cosmology.ts`, `census/cosmos.ts` and the branches' `cosmology.py`. One table replaces them: h 0.6766, matter 0.3111, baryons 0.0490, n_s 0.9665, sigma_8 0.8102, with radiation. The CMB branch has 0.823; it gives way, since haloes and records are fitted to 0.8102.

**Precision.** Cells are subtracted as integers, then offsets as doubles; the GPU receives distances from the eye. For 100,000 sprites the subtraction is done in the shader: integer cell less the camera's cell, plus f32 offsets.

## 5. Speed

### 5.1 One rule at every scale

    speed = u * g * D        u = 1 per second by default

- **D** is the distance to what is near: height above the ground, or distance to the surface of any object whose frame the camera is in; to anything ahead within twice its own radius of the flight line; to the goal; and to the object last left. Nothing else counts. In a void D is therefore the distance from the last object or to the goal, **not** to the nearest galaxy: at a few Mpc a second the way to first light would take over an hour (DERIVED).
- **g** is the user's throttle, 1/1000 to 1000, on the wheel. It is kept until changed. A second setting holds a real speed, such as 7.8 km/s.
- D combines its parts with a smooth minimum, and speed changes by at most a factor e in half a second when rising. It may fall at once. The approach is exponential, so the ground is never struck by the autopilot; hand flight stops at a set height.
- Passing stars and galaxies that are not ahead do not brake the flight. Otherwise leaving a galaxy at the pace of its nearest star would take hours.

It replaces `computeDistanceScaledSpeedMult`, which has a power of 0.74, a floor and a ceiling. Go-to flights move evenly in the logarithm of distance, first from the start and then toward the goal.

**Pebble to first light:** 2 cm to 6.9 Gpc is 64 e-folds, then about 6 more to slow down before the layer (DERIVED). The peak is near 7 Gpc a second, 115 Mpc a frame, close to the 141 of the Python flight. That pace holds only for planned flights with saved lists (5.3).

### 5.2 Nothing flashes

- A feature narrower than its own motion in one frame is drawn as its streak, with the same light. When it crosses the view faster than three times a second it fades to its mean. `exp/frame-rest` already does this for the sky as a whole; here it works per source and per web cell.
- Web gas always shows its mean at speed and melts in over half a second. The Python flight found that separate gas frames flash at 20 % of full brightness.
- **Limit, tested on every flight:** in any part of the view larger than a tenth of it, mean light changes by under 2 % a frame, and never reverses by more than 5 % more than twice a second. (The usual accessibility limit, from memory: three flashes a second at 10 %.)

### 5.3 What cannot keep up

At 141 Mpc a frame no tile can be made in time (early-universe). Level 7 alone is used there, from a saved list for planned flights. Free flight at that speed is slowed until level 7 keeps up. The rate it can hold is to be measured.

## 6. The far end

Front to back on the same ray, with the same transmission carried along:

galaxies and web gas -> neutral gas with bubbles (z 6 to 11) -> dark ages -> plasma -> first light -> opaque.

- **Dark ages.** To the eye, black until the sky itself glows, near z = 300. The 21 cm band shows neutral gas. A black screen is correct and the interface says why.
- **First light** is a layer 40 Mpc thick at 13.88 Gpc (z 968 to 1171). Farther than about 3 Gpc it is a stored sky map; nearer, pages; close, a march of about 31 to 62 steps. Map and pages cross-fade between 3.1 and 2.3 Gpc.
- It is the end of every ray, at every distance. From home it gives 2.7 K in microwave bands.
- Its true ripples are one part in 100,000 and invisible. Showing them needs a stated gain, printed on screen.
- The web and the first light are cut from the same noise. Seed, windows and top scale must be one definition, or the sky map and the galaxies would belong to different universes.

## 7. From a pebble to space

### 7.1 Frames that move

Today a `Frame` is fixed: cell, offset, rotation. A spinning, orbiting planet needs `pose(frame, t)`, for the origin, the rotation and their rates. The clock supplies t.

1. The camera rests in the deepest frame it is in. On the ground that is the turning body, so a pebble stays under the eye exactly while the planet spins at 465 m/s and orbits at 30 km/s.
2. On a change of frame, position, direction **and velocity** are converted at that instant. The point does not move, only its description. `settle` already does this for position; velocity and turn are new.
3. **How the camera is carried** changes smoothly with height while it moves: with the ground up to 0.02 radii, not spinning by 3 radii, no longer with the orbit by 300 radii. At those heights the flight itself is hundreds of times faster than the spin, so it cannot be seen. A parked camera keeps the frame it is in.
4. The GPU origin is the eye, every frame. There is no moment of re-basing. Planet passes use the point under the eye, in km.
5. "Up" turns from local vertical to free over the same heights. The view does not roll by itself.

Smallest step of a double: 1 nm at Earth's radius in the body frame, 0.02 mm at 1 AU (DERIVED). A pebble must be addressed in its body's frame, which it is.

### 7.2 Streaming low and fast

**Always resident:** the whole globe to level 3 (510 pages, 33 MB, texels of 25 km), a globe map of clouds and wind, and the air tables. Any ray has an answer in every frame.

**A fixed amount a frame.** Page bakes are capped (16 a frame, TARGET). If more are wanted, the wanted level is made coarser by half the base-2 logarithm of the excess, smoothly, for all pages at once. Halving detail cuts the demand to a quarter. The order is: a hole in the predicted view, then the largest error on screen.

Pages of 64 x 64, texel 1.5 `e` pixels, eye 65 degrees wide (all DERIVED; ground without relief, nothing hidden):

| Flight | In view, e = 1 | New a frame at 60 | In view, e = 1.5 | New, e = 1.5 |
|---|---|---|---|---|
| Walk, eye 1.7 m | 5500 | 3 | 2600 | 2 |
| 30 m/s over trees at 30 m | 5800 | 32 | 2600 | 14 |
| 1 km/s at 1 km | 4400 | 32 | 1900 | 14 |
| **7.8 km/s at 10 km** | **3400** | **24** | **1500** | **11** |
| 7.8 km/s at 30 km | 2900 | 8 | 1300 | 4 |
| 7.8 km/s at 100 km | 2400 | 2 | 1100 | 1 |

- **The planet plan's pool of 2700 pages holds e = 1.5, not e = 1.** At e = 1 it would need about 6000 pages, 390 MB.
- **Flat pages far away** (sea, plains whose relief is under a pixel) may also be coarser **along** the view, where a pixel covers more ground. Relief that faces the eye may not: it is not foreshortened, and would blur.
- Flight at 10 km needs about 650 pages a second at e = 1.5 and 1460 at e = 1. Planet-speed's CPU baker made 8 to 30 a second of bare moon and 4 to 16 of carved land for a core (MEASURED there). **The GPU baker is therefore a condition, not an improvement.** Its time is not known.

- **Land maps** (erosion, history) take seconds of a core each and cannot follow. Flight uses the coarser map plus the same seeded fine noise. A finer map waits until its change is under half a footprint or out of view.
- **Clouds** move with the camera in rings of columns, each twice as coarse. A ring adds one row at a time. The coarsest ring is the globe map.
- **Air** is a table by height and sun angle, so it costs the same at any speed.
- **Stones, plants, cities** are placed by seeded cells. They exist only from the level where they reach a pixel; below that they are in the page's shares.

### 7.3 The film

**Pebble to space and back to the same pebble.** Eye 2 cm from a pebble, up through air and cloud, to ten radii, around the night side, down to the same pebble. About 20 e-folds each way: 45 s or so at the default rate.

| Checked on every frame | Pass (TARGET) |
|---|---|
| Difference from the same frame at a quarter of the allowed error | Under the knob's own error; no single frame stands out by more than 3 times its neighbours |
| Previous frame moved by known motion, against this one | No step at a frame change, page arrival or rung change |
| Same height going up and coming down | Same picture |
| First and last frame, clock stopped | Identical. Clock running: the pebble in the same pixel, light differing only by the sun's move |
| Pixels with no page of any level | 0 |
| Mean light | The flash limit of 5.2 |
| Frame time | Median and worst in 100, by height |
| Views | Visible, thermal infrared, raw |

It is made three times: on an airless moon (step U8), on an Earth-like world with air, cloud and sea (after planet step 9), and continued unbroken to first light (step U12).

## 8. One ladder of detail

### 8.1 One knob

`e` is the error allowed on screen, in pixels; 1 by default. A coarser level may be used when **both** hold:

- its edges and features are misplaced by less than `e` pixels;
- its mean light, in every channel over an 8 x 8 px block, is wrong by less than `1 % x e`.

Every system takes `e` from one uniform: galaxies, pages, clouds, plants, water, rings. Speed is traded there and nowhere else. The second test matters most: far ground usually fails on light before it fails on shape. In the raw view `e` is 0.25.

### 8.2 What is smaller than a pixel

It is kept as four numbers in the page: **cover** (area share of each substance), **mean slope and its spread** (which becomes roughness), **self-shadow** (light lost by sun height) and **warmth spread**. Light is worked out from those, so far ground keeps its brightness and grain and does not turn smooth. They are averages of the finer level, never set by hand. A flat-field test lights both levels from four sun heights.

### 8.3 The levels

Sizes are on screen at e = 1. Bytes are COUNTED from formats where a format exists, else TARGET. Reads a pixel are estimates.

| Thing | Level | Size on screen | Bytes | Reads/px | What is lost | How the change hides |
|---|---|---|---|---|---|---|
| **Moon, planet** | Point with phase curve | under 3 px | 32 | 1 | Shape | Same total light, 2 to 4 px |
| | Lit disc: mean surface, air rim, eclipse | 3 to 24 px | 256 | 2 | Places on the ground | Disc colour is the globe's own mean |
| | Globe from resident pages | 24 px to 800 px | shared 33 MB | 4 | Below 25 km | Levels blend by fraction |
| | Regional pages | larger | 65 kB a page | 6 | Under 1.5 px | Same |
| | Ground: displaced, own relief | texel under 0.3 m | 65 kB a page | 8 | Overhangs, unless a mesh | Relief grows from the page's own bump |
| | Stones, litter | over 4 px | 32 each | 4 | - | Dissolve into the page's relief |
| **Tree** | Cover share | under 2 px | in page | 0 extra | Single trees | Share equals crown area |
| | Lit canopy: height, gaps, sun and shade | 2 to 12 px | 8 a texel | 2 | Trunks | Canopy height is the trees' own |
| | Simple crown: a few ellipsoids of leaf density | 12 to 100 px | 256 a kind, 32 each | 3 | Single leaves | Same leaf area and gap share |
| | Full tree | over 100 px | about 1 MB a kind | 6 | - | Leaves separate out of the same density |
| **Cloud** | Cover and mean brightness on the globe map | texel under 1 px | 8 a texel | 1 | Relief | Same cover and depth |
| | Relief: top, base, depth | cloud under 40 px | 16 a texel | 4 | Hollow parts | Blended by level |
| | Columns, marched | 40 px and up | 63 MB in all | 40 to 100 | Billows under 2 px | Billow octaves fade by footprint |
| | Near billows | inside, or under 1 km | in columns | up to 450 | - | Octaves fade in |
| **Water** | Mirror share by wind, foam share | waves under 1 px | in page | 1 | Waves | Slope spread is the wave field's own |
| | Slope maps | 1 to 6 px | 30 MB | 3 | Height | Longest waves first |
| | Displaced surface | over 6 px | same | 6 | - | Same waves |
| **Rings** | Strip: brightness and depth by radius | clumps under 2 px | 64 kB | 1 | Wakes | Same depth |
| | Wakes and lanes | 2 px and up | tiles | 4 | Pieces | Mean kept |
| | Pieces | over 4 px | 32 each | 6 | - | Placed by seed out of the wake's density |
| **City** | Cover, mean height, night light share | block under 3 px | in page | 0 extra | Buildings | Same light by night and by day |
| | Blocks as boxes | 3 to 60 px | 16 each | 2 | Fronts | Same heights |
| | Buildings | over 60 px | per kind | 6 | - | Fronts fade in by footprint |
| **Galaxy** | Mean, sprite, page, inside | section 2 | 0, 64 B, 8 to 32 B a page px, shells | 0, 1, 1 to 4, 8 | section 2 | section 2 |
| **Star** | Mean light, point, disc | under 0.1 of the noise; under 2 px; over | 0, 16, 256 | 0, 1, 4 | - | Light added to one is taken from the other |

Cities have no owner branch that was read; that row is a shape, not a plan.

### 8.4 Separate levels for costly work

| Work | Coarser than the surface by | Allowed because |
|---|---|---|
| Sun shadow far from its caster | up to 8 times, by its own blur | The Sun's half degree softens it: 1 m of blur about 110 m away |
| Shadow of cloud on ground | 4 to 8 times | Same |
| Sky light, bounced light | 8 to 16 times | Smooth; contact darkening stays in the page |
| Cloud march | half size, a quarter behind haze | Joined by distance |
| Air | table | No detail |
| Galaxy behind a planet | stored, at the noise it is seen through | Planet plan 3.5 |

### 8.5 Spend less where nobody looks

- **Behind the horizon:** no page beyond it is asked for, except one ring for the climb.
- **Behind fog or cloud:** a page's allowed error is divided by the light let through; at 5 % it is 20 times larger. Last frame's transmission is used, with a margin, and never makes a hole.
- **Night side:** the error is measured against the exposed picture. Moonless ground falls several levels; lava, cities and thermal bands do not, since the test is in the channel shown.
- **Fast motion:** off at first. It will allow errors up to the length of the streak, and only after its film has been approved.

## 9. View modes and bands

Rows are what each rung needs so that it answers in every mode. **Per galaxy, not per frame:** each has its own shift, so each needs its own band rows.

| Mode | Mean and sprite | Page and inside |
|---|---|---|
| Ultraviolet to near infrared | Three parts (old round, disc, young) through a table by age and shift | March |
| Thermal infrared, sub-millimetre | Dust light: power and temperature from the record. **Missing in the record's eight bands (fuv to k)** | Dust emission |
| Radio, 21 cm | Synchrotron and hot gas from star formation; hydrogen mass. **Missing** | Gas rows; synchrotron missing in live; `exp/full-spectrum-near` has files for it, not reviewed |
| X-ray, gamma | Binaries, hot halo, nucleus. **Missing** | Hot gas; mostly missing |
| Hydrogen between galaxies | One transmission table by z and wavelength | Same table |
| Dark matter view | Halo terms (`dark-matter.ts`), closed columns | Same terms, clumps |
| Lensing on or off | Points moved and brightened by the summed haloes | Bent `ray_leg` |
| Linear and finished output, raw | Same data | Raw: no reuse, e = 0.25 |

- A sprite holds amounts by age group and dust, not three finished colours. A band change is then one small table, not 100,000 records.
- The redshift table of `spectra.ts` ends at z = 4 and clamps. It must reach at least z = 12, better by shifting rest-frame spectra than by tables.
- `packed-light.wgsl` shares one exponent between channels; the planet plan's scale per channel applies here too.

## 10. Budget at 3024 x 1890

MEASURED on an M3 laptop, moving, shared GPU, commit 14c6bce0: face on 30 ms, edge on 52, three galaxies 39, close 47, inside near the Sun 429 (a newer version roughly 99 to 116). The galaxy itself is above 17 ms and other lanes are lowering it. Below is what the universe **adds**.

| Added work | ms, estimate |
|---|---|
| Tile lists of systems and sprites | 0.4 |
| 100,000 sprites, most under a pixel | 1.0 |
| Page building, a share of a march each frame | 3.0 |
| Composing pages | 0.8 |
| Mean light, web, first light when far | 0.4 |
| **Sum** | **5.6** |

**How many at once.** None is marched live from outside; all are pages. The budget pays for one full-screen page, or two at a coarser level; there is no fixed limit in the shader. Inside, one host has a live near part and shells.

**Life of a page in an approach.** At one e-fold a second a page made for the middle of its use serves about 18 frames. A whole march is 30 to 52 ms (MEASURED, above), so a full-screen galaxy in a fast approach costs 1.7 to 2.9 ms a frame (DERIVED). Two exceed the 3 ms, and then pages are made coarser, by the knob.

How many pages depends on the lens (DERIVED, 1890 px high):

| View | 10 kpc length spans | Pages |
|---|---|---|
| 40 degree lens | 8 px at 3.2 Mpc, 1 px at 26 Mpc | A few; tens in a cluster |
| Deep field, 0.05 arcsec a pixel | about 24 px at z = 2 | **Hundreds to about 1000** |

The deep field is the hard case for pages, not the wide flight. A thousand pages of 64^2 are 4 million rays, three half-size frames. At 3 ms a frame that is about 0.5 to 0.9 s, asked for during the zoom (estimate). The slots behind them are the unknown.

| Memory (COUNTED from formats unless marked) | MB |
|---|---|
| Sprites, 100,000 x 64 B | 6 |
| Tile lists | 8 |
| Small pages, 1024 x 64^2 x 8 B | 34 |
| Large pages, 16 x 512^2 x 32 B | 134 |
| Galaxy maps, 4 large and 32 small slots | 26 |
| Sky map of first light; its near pages, only when near | 26; 62 |
| **GPU, added** | **about 235** |
| Brick pool | as today, shared |
| Catalogue on the CPU (early-universe's count) | about 150, plus records |

Near a planet, large galaxy pages shrink to make room: the planet plan's ceiling of 925 MB holds for the sum.

**Whole frame, with all levels on (TARGET; no planet pass has been timed)**

| Part | Pebble | Treetop | 10 km | Orbit | Far away |
|---|---|---|---|---|---|
| Page bakes | 0.5 | 0.8 | 1.5 | 0.5 | 0.1 |
| Weather, air tables | 0.4 | 0.5 | 0.5 | 0.5 | - |
| Raster: stones, plants | 0.3 | 1.8 | - | - | - |
| Trace | 1.0 | 0.8 | 0.8 | 0.5 | 0.1 |
| Light on surfaces | 1.0 | 1.0 | 0.8 | 0.8 | 0.1 |
| Clouds | 0.6 | 0.7 | 1.5 | 0.6 | 0.1 |
| Resolve | 1.0 | 1.0 | 1.0 | 1.0 | 0.2 |
| Stored sky, stars, sprites | 0.8 | 0.8 | 0.8 | 1.5 | 1.5 |
| Optics, look, display | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 |
| **Frame** | **9.1** | **10.9** | **10.4** | **8.9** | **5.6** |

Estimates from counts were about 2 times too low before (object-speed). Doubling all but the optics gives 14.7, 18.3, 17.3, 14.3 and 7.7 ms. So treetop and 10 km may miss 17 ms, and then the knob brings them back. "Far away" means in open space with the galaxy stored, not marched.

## 11. A. What assumes one galaxy

Found by reading and searching the live tree at f69cebb7. Counts of files are from search.

| Where | Assumption | Fate | Step |
|---|---|---|---|
| `src/session/renderer-session.ts` `SessionState { params, camera, obs }`, `paramsEpoch`, `prepareEdit` | The scene is one parameter set | **Replaced** by `Universe`, `View`; an epoch per address | U2 |
| `src/photometric/scene/galaxy-spec.ts` `buildGalaxyScene`, `childSeed` | A scene is a list made from one parameter set, sharing light, stars and dust by n, turned about z only | **Deleted**. `PhysicalGalaxySpec` idea lives on as the record | U2 |
| `params.placements` (`types.ts`, `procedural.ts`, `catalogue-worker.ts`, `volume/placement.ts`, `camera-starfield.ts`, `bench/*`, `tests/motion-paths.ts`) | Clones | **Deleted** | U2 |
| `mergerActive`, `mStage` and the rest of the merger numbers (30 files under `src`) | A mode with two progenitors | **Deleted as a mode.** `sim/merger-sim.ts` and `scene/deformation.ts` **move** behind the pair node | U2 |
| `kpcPerUnit`, `galaxyScale` (42 files under `src`), `SCENE_RADIUS` in `scene/frames.ts` | One unit for the scene | **Moved** into the system | U1 in the scene, U2 in state |
| `volume/host.ts`: `systems` 256 x 4 bytes; `slice(0, 4)`, which **silently drops** the fifth galaxy; a 512^2 gas map for each; a box of 4.8 by 2.25 units whatever the size on screen; one `lBol`, one halo, `VT_CONTENT_CAP` differing for one galaxy or several | Four systems; one light scale | **Replaced** by slots | U1 |
| `volume/host.ts` `setScene` | Any change rebuilds tree, pool, maps | **Replaced** by add, remove, change | U1 |
| `volume/host.ts` `filter(g => g.ctx.gas)` | Galaxies without gas are not in the tree | **Changed**: every galaxy is a system | U1 |
| `volume/layout.ts` rows 0 to 3 of the frame block (row 4 too in `exp/full-spectrum-near`); `ObsUniform.k_ext_flags.xyz` | One set of bands | **Moved** into the system block | U1 |
| `dust-volume-march.wgsl` loops to `vt_frame.epoch.z`; `clips: array<DustClip,4>` there and in `stellar-source.wgsl`, `stellar-spectra.wgsl`; `ModelKey, 4` | All systems, at most four | **Replaced** by a list per tile, slot index | U1 (slots), U4 (list, arrays gone) |
| `dust-volume.ts:882` `slice(0,4)`; `t_star` layers | Same | **Replaced** | U1 (slots), U4 |
| `volume/closure.ts` `Disc[]`, planes shared by all discs | One page for the scene | **Replaced** by one page a galaxy | U4 |
| `subsystems/camera-starfield.ts` one `ctx`; 8192 held cells; `lod-worker.ts` `setContext`; `prefetch.ts` | Stars belong to the camera and the one galaxy | **Moved**: a star source per slot, cells by address | U1 (source per slot), U2 (worker takes addresses) |
| `renderer.ts` `clusters`, `currentData`, `lastModelKey`, `counts_pad` seed | One catalogue, one seed | **Moved** into the slot | U1 |
| `deep-field.ts`, `light-cone.ts`, `field-tiles.wgsl`, `localTable`, `field_profile`, `eval_cosmic_web_3d` in `sky-layers.wgsl` | The sky is not the scene | **Deleted**. The measured counts stay as a test target; the profile code moves into the sprite | U5 |
| `foreground_stars`, cirrus, `observingSite`, `in_situ` | The Milky Way painted in front | **Deleted**; its light comes from the Milky Way | U5 |
| `ObsState.distanceMpc`, `redshiftZ`, `enableDeepField`, `deepFieldDensity`, `enableForegroundStars`, `cirrusStrength` | Typed-in place of the one galaxy | **Deleted**; worked out from camera, target and clock | U5 |
| `lensing.ts`, `lens-and-sky` uniforms, `einsteinRadius` and 13 more lens fields | A lens laid over the picture | **Deleted** at U10; mass terms take over. The "Einstein cross" and others become placed scenes | U10 |
| `milky-way.ts`, `solar-neighbourhood.ts`, `local-ism.ts`, `hipparcos-data.ts` | Special case when single | **Moved** into the Milky Way's edit | U2 (into the edit), U6 (last special cases) |
| `presets.ts` (`ALL_SCENARIOS`), `real-galaxies.ts`, `surprise.ts`, `from-votes-photometric.ts` | Starting parameter sets | **Moved**: edits and picks | U2 |
| `procedural_defaults.json`, `defaultParams` | Defaults for the scene | **Moved**: defaults of an edit's editor | U2 |
| `rosse-core/camera.ts`, `camera-state.ts`: `zoom`, `panGal`, `orbitDistance` in galaxy units, `distHr` | The galaxy is the origin | **Replaced** by target address, place and lens. An orbit is about a target | U2 (target, place), U3 (speed rule) |
| `ui/schema.ts`, `panel.ts`, `viewpoints.ts`, `status.ts`, `history.ts` | Controls edit `params` | **Replaced**: controls edit the selected address; add search and go-to | U2; search and go-to at U5 |
| `export.ts` link, saved state, splat export; `app/viewer-api.ts`; `headless.ts` | Saved state is `params` | **Replaced** by `Universe` and `View`. Old links stop working, as agreed. Splat export takes an address | U2 |
| `bench/scenarios.ts`, `session-engine.ts`, `tests/motion-paths.ts`, `tools/perf/*`, `tools/look/capture.mjs`, `tools/closure-cache/*`, `tools/phase0/*`, `tools/real-galaxies/*` | A preset id and a path in its units | **Replaced** by universe scenes and paths by address | U2 |
| About 30 unit tests that build one context | Component laws | **Kept**, through a helper that makes one record. `galaxy-scene`, `merger-prewarm`, `deep-field`, `light-cone` tests are **replaced** | Each in the step that replaces what it tests |

Not searched line by line: `sim/`, `film/`, `tools/dust/`, `src/graph/`.

## 12. B and C. Build order and deletions

**The rule for every step.** On the live branch each job has exactly one path at every commit. A step takes a whole job over and deletes what did it. Until its step comes, a job (such as the sky) keeps its present only path. Comparison is against **saved images**, never against old code kept alive. A bridge may exist inside a work branch and must be gone before landing.

"Two galaxies" was to be step 1. The later decision puts one galaxy through the new path first; it is the fourth step, U3, and stays small because the ground is laid.

| Step | Lands, with picture and check | Deleted in the same step |
|---|---|---|
| **U0** Reference set | 24 saved views at f69cebb7: inside, outside, edge-on, merger, three measured galaxies, in visible, infrared, H-alpha and 21 cm, two noise seeds each. Sky layers off in half of them | - |
| **U1** Slots | Bands, unit, light scale and star source inside the system; add, remove, change one system; one galaxy in it. **Picture equals U0** within one 8-bit step on 99.9 % of pixels. Report: hot loop cost, time to build one slot at 512 and at 64 | `setScene` rebuild, frame-wide band rows, scene-wide `kpcPerUnit`, `VT_CONTENT_CAP` split, gas filter, the buffer and `slice(0, 4)` for four systems, the camera-owned star source, `clusters` and `lastModelKey` in the renderer |
| **U2** Universe state | `Universe`, `View`, edits, frames with `pose(t)`; presets, editor, links, bench and capture tools go through it. A merger is a pair of slots. Same pictures as U0, within the spread of its two seeds | `SessionState.params`, `buildGalaxyScene`, `placements`, merger mode, `childSeed`, old links, "triple"; camera `zoom`, `panGal`, `orbitDistance`; controls, export and tools that edit `params` |
| **U3** Two galaxies | Two census galaxies 780 kpc apart, one flight. Below | `computeDistanceScaledSpeedMult`; the fixed near clip; the speed floor in galaxy units |
| **U4** Pages per galaxy | The light checks of U3 again, now sprite against page. Three galaxies of very different size on screen; one flight in, one through; shells for the host only | The scene-wide closure page; **the live march of a galaxy from outside**; every loop over all systems; all arrays of four (`clips`, `ModelKey`, `VT_MAX_OVERLAP`) |
| **U5** The sky is galaxies | Catalogue, sprites, mean light. Zoom from a wide view to a deep field, then fly to one of its dots. Counts match the measured ones within a factor 1.3 to magnitude 28 | `deep-field.ts`, `light-cone.ts`, their tables and shader parts, `neighbours`, hashed foreground stars, painted cirrus, `distanceMpc`, `redshiftZ`, `enableDeepField`, `deepFieldDensity`, `enableForegroundStars`, `cirrusStrength` |
| **U6** Home | The Milky Way as a named galaxy: view from the Sun, out to M31, back | The special cases for a single galaxy near the Sun |
| **U7** Crowds | Group, field, cluster, compact group, void, wall | - |
| **U8** Pebble to space, airless moon | Film of 7.3. Needs planet steps 3 and 4 | - |
| **U9** Clocks | One cosmology, `eta(X)`, shift; z = 2 and z = 8 seen from home and from inside | The other three cosmologies |
| **U10** Mass | Dark matter view and lensing from the same terms; a cluster bends real galaxies behind it | `lensing.ts` overlay and its 14 fields |
| **U11** Web | Gas between galaxies, bubbles, 21 cm dark ages, streaks at speed | Noise-texture web |
| **U12** First light | The layer, then one unbroken flight from a pebble to it | - |

U8 can run beside U4 to U7, since it needs only U2. The planet lanes go on throughout.

**U3 in detail**

- *In:* two galaxies with gas and an empty `cannotDraw`, of different mass, kind and tilt. Two records, two slots, free orientation, sprite and the present march; pages take the march over at U4. No catalogue.
- *Needs first:* the census merge, a sprite pass, and the tilt law for `seen`. Without the tilt law the edge-on check cannot pass.
- **At 780 kpc a galaxy is not a point.** A 30 kpc disc there is about 100 px across with a 40 degree lens (DERIVED). To show a dot growing to full, the flight must start farther out: about 78 Mpc from both, where that disc is 1 px. It passes galaxy B close by, then crosses the 780 kpc to A. One path, both cases.
- *Shows:* A and B growing from one shared dot, separating, B filling the view, A growing behind it.
- *Checks:* total light of each against `size^-2` to 2 % through the switch, in four bands; edge-on and face-on; no single-frame step over 1 %; same frame forward and backward; both galaxies differ in every record number; frame time.

## 13. Test scenes

| Scene | Measures |
|---|---|
| Inside a disc | Near part and shells; stars with owners; host's light at zero distance |
| Group (3 large, 30 small, realistic spacing) | Pages of unequal size; the usual case |
| Field | Sprites, flux cut, mean light; the cheapest frame |
| Cluster, core and outskirts | Most pages in a wide view; gas-free galaxies; lensing |
| Compact group | Several galaxies overlapping, some interpenetrating: the worst case |
| Void | Nothing near: speed rule, mean light, no wasted work |
| Wall | Structure in the mean; streaks at speed |
| z = 2, from home and from inside | Shift, dimming, the size minimum; full brightness on arrival |
| z = 8, the same two | Hydrogen's cut; thick lumpy discs, which `cannotDraw` still lists |
| Deep field by zoom | Slots a second; hundreds of pages |
| Turn by 180 degrees | Records a second |
| Dark ages | Black by eye, gas at 21 cm; notes on screen |
| First light, 3 Gpc, 300 Mpc, inside | Map to page to march; temperature table |
| **Pebble to first light and back** | Everything at once: no jump, no hole, flash limit, frame time by height |

Each runs in visible, infrared, 21 cm and dark matter views, with clocks 1 and 3; clock 2 in field and group.

Closer, equal-sized groups like today's "triple" stay only as the compact group and the merger.

## 14. D. Running speed work: what carries over


Read from the branch heads named; nothing was run.

### The five rules every lane can code against today

1. **A list, not a scene.** A pass receives a list of galaxy systems for its tile or ray, possibly empty. It never loops over "all systems of the scene" and never assumes system 0 exists.
2. **Everything physical is per system:** transform, unit (kpc per unit), band rows (extinction, albedo, g, dust emission), light per unit, redshift factor, star map layer. Nothing galactic may sit in a frame-wide uniform.
3. **A stored picture belongs to one system.** Pages, shells and portraits are keyed by galaxy slot and record version, and end at that galaxy's edge. Order between galaxies is made by the composer, front to back.
4. **Systems come and go one at a time.** A lane needs `add(system)`, `remove(system)` and `change(system)`; it must not rely on a scene key that rebuilds everything.
5. **Lengths are pixels or the system's own unit.** No fixed radius in "scene units", because there is no scene unit any more.

Rule 2 is the largest change and the only one that touches hot loops. The others are mostly about who owns what.

### Lane by lane

| Lane (branch, head) | Carries over unchanged | Must stop assuming |
|---|---|---|
| **Shells** (`exp/inside-shells` 95ebf731, `exp/shell-age` cbaacfd5) | Depth shells by direction, one life per shell, band-of-rows schedule, two copies with a plain swap, stored format, prediction of the camera at mid-life | That the last shell runs to infinity: it ends at the host galaxy's edge, and other galaxies are composed behind it. That radii are fixed scene units (`shellRadii`, near to 6): give them in the host's unit. That one `k_ext` ratio holds for the whole ray (`sh_kv`): true inside one host, so shells hold the host only. `discs: Disc[]` for row costs becomes the one host. One shell set exists, for the galaxy the camera is inside; none in a void. In an overlap (a merger) the partner is marched live or paged, not put in the host's shells |
| **Transport / dust walk** (`exp/transport-split-next` ef9c7c4e, `exp/walk-lock` 9df81b11) | Sample allocation by error share, nested power-of-two counts, split kernels, eight column quantiles | That systems are `0 .. vt_frame.epoch.z`: take the ray's list. That bands are frame-wide: `obs.k_ext_flags.xyz` and `vt_tables` rows 0 to 3 move into the system. "Rays through several systems take the plain march" goes: a page marches one galaxy, and only a group that interpenetrates marches a list. `clips: array<DustClip,4>`, `VT_MAX_OVERLAP` and layer index `stellar_sys` give way to a slot index into a buffer of any length |
| **Page march / closure pages** (`exp/closure-cache` 14c6bce0, already in live) | Depth planes, pose tolerance, share per frame, extrapolated camera, still-image completion | That one page holds the whole scene. `closure.ts` takes `Disc[]`, tests whether **all** discs lie in one plane, and takes its range from the farthest disc. It becomes one page per galaxy, sized by that galaxy's size on screen. This is the same object as the far-galaxy portrait, so this lane owns the middle rung of the ladder and `object-speed-2`'s cards should fold into it |
| **Light grid** (light froxel in `dust-volume-march.wgsl`; the picture and count tools of `exp/frame-rest`) | Camera cells, one build a frame, light per unit of extinction, hardware filtering | One frame-wide depth range over all systems (`dv_froxel_range` loops over them). With a galaxy at 0 and another at 780 kpc the slices would be wasted on the void. The grid covers only the galaxy being marched (the host when inside, or the one whose page is being made), ranged to it; a paged galaxy is lit by its own light bricks when its page is made. Cells mix light in three bands of one redshift: the grid stores rest-frame groups or belongs to one system |
| **Scene pass** (`exp/frame-rest` 805a2014, `exp/frame-overhead` d9725a3d) | Sources prepared once a frame, boxes per tile, sharp part at full size and the rest on two-pixel cells, **the racing sky fading to its mean** (`skyTravel`, `sourceShare`, `unresolvedMean`) | The source: `projectCone`, `cohorts`, `fieldTable`, `localTable` and the hashed foreground stars are deleted. The input becomes a buffer of far-galaxy sprites with their own flux, shape and shift. `skyTravel` uses the middle slice of the cone; it must be per source, by that source's own motion on screen, or near galaxies streak wrongly. `drawnMean` comes from the catalogue's flux cut |

Also affected, though not on the list: `exp/full-spectrum-near` 784e3ae3 (its band tables and starlight tables must be laid out per system from the start; it has the most to redo if told late), `exp/nebulae-next` 7f6330f5 and `origin/cloud/live-variety` 50ef85b3 (region and cloud lists per system slot, not one catalogue per scene).

### What to tell each lane in one line

- Shells: keep going; host galaxy only, host units, end at the edge.
- Transport: keep going; replace the loop over systems by a list argument and read bands from the system block.
- Page march: change target now, from one page per scene to one page per galaxy.
- Light grid: keep the kernel; range it to the one galaxy being marched and stop looping over all.
- Scene pass: keep the binning and the racing-sky rule; do not spend more on the cone, its cohorts or its tables.
- Full spectrum: put band rows in the system block before anything else lands on top.

### Not verified

No timing was made for any of these changes. The cost of band rows per system in the hot loop is unknown and is the first thing to measure (one extra index per table load, COUNTED from the shader; no milliseconds claimed).

## 15. The interface needed from the catalogue

CPU workers only. Lengths in comoving Mpc, times as conformal time in Mpc (light travels 1 per 1), masses in solar masses. All results are plain typed arrays and are transferred.

```ts
type LatticeCell = { level: number; cell: [number, number, number] };       // spacing 512 / 2^level comoving Mpc
type Address     = LatticeCell & { path: number[] };                        // satellites, then stars, bodies
interface Cosmology { eta(a): number; a(eta): number; age(a): number; growth(a): number; chiMax: number }  // THE one table

interface HaloTile {                       // pure function of (seed, level, cell); never of time or camera
  key: LatticeCell; count: number;
  name: Uint32Array;                       // 2 per halo
  cell: Int32Array; offset: Float32Array;  // final place at growth 1: whole Mpc cells and the rest, 3 each
  psi1: Float32Array; psi2: Float32Array;  // so that place(eta) needs no second visit
  born: Float32Array; ends: Float32Array; parent: Int32Array;   // growth at birth and merging
  growthPath: Float32Array;                // mass at the fixed time knots
  box: Float32Array;                       // where its haloes really lie, all times: 6
  bound: Float32Array;                     // [knot][rest band group]: largest light of any member
}

interface Cone { apex: FramePosition; etaNow: number; s: number; origin: FramePosition;       // the clock, as numbers
                 axis: Vec3; cosHalf: number; chi: [number, number];
                 cut: { bandWeights: Float32Array; flux: number } }        // no mode names

interface Catalogue {
  tile(key: LatticeCell): Promise<HaloTile>;
  find(cone: Cone, max: number): AsyncIterable<FarEntries>;                // brightest first, in batches
  record(at: Address, eta: number): Promise<GalaxyRecord>;                 // equals the entry's light exactly
  pair(at: Address): Promise<{ other: Address; ratio: number; etaMerge: number; orbit: Float32Array } | null>;
  mean(bandWeights: Float32Array, cut: number): Promise<Float32Array>;     // light below the cut, by time knot
  density(key: LatticeCell, eta: number): Promise<Float32Array>;           // coarse web density, for mean light and gas
  locate(name: Name, hint?: LatticeCell): Promise<Address | null>;
  pick(wish: Wish, near?: FramePosition): Promise<Address>;                // search and "surprise"
  edits(list: Edit[]): void;                                               // applied inside find, record and mean
}
```

**FarEntries**, 64 bytes each, straight to the GPU: cell and offset (18 B), name's low word (4), tilt, angle and turn (6), three sizes and flatness (8), light by age group in and out of dust (12), dust depth and temperature, dust power (6), radio, X-ray, nucleus (6), weight at the two knots and flags (4). The exact packing is yours to choose; the content is not.

**What it must promise**

| Promise | Test |
|---|---|
| Same bits on every machine and thread count | Hash of 20 tiles; deterministic `exp`, `log`, `sin` |
| Same halo from either level where two meet; one name | Counts and names across level borders |
| `find` never misses: any galaxy over the cut is returned | Against a full scan of a small volume |
| No light lost or counted twice | entries + mean is constant as the cut moves, to 1 % |
| Continuous in time | Slide `etaNow` and `s`: no light jumps over 1 %, no entry appears above the cut |
| Entry equals record equals page's target | Exact, by band group |
| 64-bit arithmetic stays on the CPU | WGSL has no 64-bit integers; nothing on the GPU hashes a cosmic cell |
| Counts | Within 1.3 of the measured ones to magnitude 28. Today's Python is about half beyond that, and halo clustering 10 to 35 % low |
| Rates, one worker | Report: tiles a second by level, records a second by z, time for a first sky of 100,000 |

Needed from the census as well: a tilt law for `seen`; light beyond the eight bands (dust emission, radio, X-ray); a light-only fast path (under 5 us, TARGET) giving the same numbers as the full record.

Until it is ready, U1 to U4 use a stub with the same types and a handful of galaxies. The stub is replaced at U5.

## 16. Branches: order, clashes, rewrites

Overlaps come from each branch's own commits, not from the backup commits they sit on.

| Order | Branch | Own `src` files | Clashes | What to take |
|---|---|---|---|---|
| 1 | `exp/planet-ball` 0d49af69 (**local only, not on the public remote**) | 45, with nested frames and endless-zoom | With the next: 26 files, including `host.ts`, `layout.ts`, `closure.ts`, `renderer.ts`, march, sampler | All. It has the frames U2 needs |
| 2 | `exp/full-spectrum-near` 784e3ae3 | 128; contains all of live | As above | All, **with band rows per system from the start**. Newer than the `backup/full-spectrum` named in the planet plan |
| 3 | Speed lanes: `exp/inside-shells`, `exp/shell-age`, `exp/transport-split-next`, `exp/frame-rest` | 13, 14, 5, 7 | All change `dust-volume-march.wgsl`, except frame-rest | Section 14 |
| 4 | `cloud/galaxy-census-2` b8562e0e | 22: 9 new, 13 changed | **19 with full-spectrum-near, which already holds an older copy of `census/`** (without `sprite`, and with an older `drawn`, `galaxy`, `formation`) plus its own `history-pool.ts` | The newer `census/`, with `history-pool.ts` kept. The change to white balance for every galaxy lands alone, with its own pictures. The 25 % longer settling must be explained first |
| 5 | `cloud/dark-matter-view` 859fff12 | 17, on the current live base | 3 with planet-ball: `renderer`, `types`, `host`; 3 with census; 8 with full-spectrum-near | At U10; its terms already at U5 for the mean |
| 6 | Catalogue job | New files | None expected | U5 |
| 7 | `cloud/object-speed-2` 5f80d289 | 10 new shaders | None by file | The cards fold into pages; its march for objects goes to discs and remnants |
| 8 | `cloud/lensing-system` | Not reviewed here | Known to touch `layout.ts` and the march | U10 |
| 9 | `cloud/early-universe` 37cd9cbd, `cloud/cmb` 517aead3 | **None: Python only** | None | Rewritten: web gas at U11, layer at U12 |

Orders 1 and 2 are the difficult merge, and it comes first because everything else builds on it. It should be done before U1 starts, by one person, while the lanes in 3 pause on `host.ts` and `layout.ts`.

**Must be rewritten, not merged:** the web, haloes and light cone (Python to TypeScript); web gas; the first-light layer and its page maker; scene building and session state; the sky.

## 17. Corrections to the planet plan

| Planet plan | Correction |
|---|---|
| Sections 0 and 3.5: "the galaxy seen from a planet is stored" | Sky tiles store **the host galaxy only**. Other galaxies and first light are drawn after them, behind their transmission. Their place moves too slowly to matter, but their light must not be frozen into the host's tile |
| 3.3 `pixel = F + S_near + ...`, with `M` "the galaxy's light" | `M` is the composer's whole result behind the body: host, other galaxies, mean light, first light |
| 2.4 and 3.4: one band set a frame | Band rows belong to the system. A planet uses its star system's rest frame |
| 3.1 Body system in the tree | Unchanged in form; its parent is a star system of a named galaxy, with an address |
| Frames as fixed records | `pose(frame, t)`; the camera is carried as in 7.1 |
| 4 "One rule for detail": texel 1.5 w | Same rule with the knob `e` and the light test. Its pool of 2700 pages fits e = 1.5, not 1 (7.2) |
| 4 "Asking ahead" 0.25 to 4 s | Kept, plus a cap on bakes with the wanted level made coarser, and a globe level always resident |
| 7, step 0 `backup/full-spectrum` | `exp/full-spectrum-near` |
| 7, step 4 "Dive film" | Becomes U8, pebble to space and back. Step 9 repeats it with air, cloud and sea |
| 8, risk 2: land maps in a first dive | Flight never waits for a land map; it uses the coarser one and seeded fine noise |
| 5, "sky tiles 75 MB", ceiling 925 MB | Ceiling now covers sprites and pages too (section 10) |
| Home of one Sun-like system | `cloud/many-suns` now exists (15ed2537); it was missing when the plan was written and has not been read |

## 18. Most likely to fail

1. **Building a galaxy's slot is too slow.** Everything from groups to deep fields rests on it. *Settled at U1.* If it is over about 2 ms, small slots need maps made on the GPU from the record, without the CPU rasteriser.
2. **Per-system bands slow the inner loop.** *Settled at U1.* If so, bands are read once per span, not per sample.
3. **Page and sprite disagree in some band,** so dots change colour as they grow. *Settled at U3* in four bands.
4. **The sky cannot follow a turn or a fast flight.** *Settled at U5* by the 180 degree turn.
5. **GPU page baking for the ground is too slow for low orbital flight.** Then the ground there is coarser than wanted, never missing.

**Turned down**

- *A single universe-wide march:* most cells are empty for a million times their length, and band rows, units and precision differ per galaxy. A list of systems per ray gives the same picture.
- *Keeping the painted sky for speed:* its galaxies could not be flown to.
- *Growing today's four systems to forty:* the march is linear in systems, and each keeps its whole box, map and star catalogue however small it is.
- *Cards from a few fixed views:* 20 degrees between views shows a feature twice (object-speed tried it).
- *Triangle impostors with fixed views:* wrong light when dust and band change.

## 19. Open points

- **The sky from home will not be our real sky.** The Milky Way, its neighbours and a few measured galaxies can be real; the web beyond is seeded. Matching the true web is a separate piece of work.
- **Old saved links stop working at U2.** Agreed already; noted here because the public page has them.
- **Views of a preset lose their painted foreground stars** at U5 unless the camera stands in the Milky Way. This is correct, but looks different.
- **Looking back with a stopped clock** shows no blueshift. That is a choice.
- **Clock 1** keeps the background seen from home. That is a choice too.

## 20. What this rests on

- *Read in full:* the early-universe, CMB and census documents; nested frames, sections 1 to 8; live `host.ts` scene building, `galaxy-spec.ts` in most part, `light-cone.ts`, `frames.ts`; the census's sprite, record and chance code.
- *Read in part:* live march, sampler, camera, renderer; `web.py`, `lightcone.py`; `closure.ts`, `shells.ts`; the speed lanes' commit lists, headers and differences.
- *Not opened:* any picture; the CMB code; lensing-system; many-suns; the bodies of the speed lanes' marches; `film/`; `sim/`.
- *Not run:* anything on a GPU, any test, any timing. Page rates, sizes and distances come from short calculations.
