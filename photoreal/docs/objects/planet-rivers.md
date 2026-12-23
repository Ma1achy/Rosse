# Rivers, falls and lakes

23 Dec 2026. Code: `photoreal/tools/objects/planet-rivers/` (Rust reference and two TypeScript helpers). Pictures and clips: branch `cloud/rivers-lakes-images`. Sources, with formulas and their labels: `planet-rivers-sources.md`. Labels as in `COMMON.md`; SEARCH means seen only in a search summary, OURS a choice of our own.

**Limits of this round.** The network refused every paper host and every photograph site. No source is READ and **no photograph was opened**, so the pictures were judged against measured rules and memory. Someone must put them beside photographs. No GPU version exists; every cost here is a count, not a time.

## 1. In short

1. **One line for a river, at every distance.** The course is taken once from the solved land as a line with flow, width, depth and level. Orbit, aircraft, bank and hand's width all ask that line, so a bend cannot differ between them. A river thinner than a pixel is drawn as its *share* of the pixel, never as a dash.
2. **A flow map that keeps the water.** One small map (512 x 512) is solved on the CPU for the stretch near the eye: depth, speed, steady waves, foam, air bubbles, shelter.
3. **Ripples ride on the current in patches scattered through place and time.** Nothing is stretched by shear, nothing is reset in view, nothing repeats.
4. **Falling water is followed by the moment it left the lip.** Its pattern is carried exactly by gravity, and gaps open by themselves.
5. **Light** goes through a true moving surface to a true bed of stones, with the shared `planet-water` module and a record of what is in the water. All kinds of water below are records of one code.

## 2. What each source gave

See `planet-rivers-sources.md` (28 sources, all SEARCH, many numbers RECALL). What was taken:

| Taken | From | Where |
|---|---|---|
| Width as root of flow | Leopold and Maddock 1953 | `hydro.rs` |
| Speed from depth over stone size, one rule for deep and rocky streams | Ferguson 2007 | `hydro.rs` |
| Width as g^-0.23 | Parker and others 2007 | `hydro.rs` |
| Kinds of bed by slope | Montgomery and Buffington 1997 | `hydro.rs` |
| Bends grow by curvature felt upstream | Howard and Knutson 1984 | `course.rs` |
| Steady waves over a bed: length 2 pi U^2 / g, none under 0.23 m/s | Lamb; Kennedy 1963 | `flow.rs` |
| Boils a few depths apart | Jackson 1976 | `stretch.rs` |
| A fall comes apart near 6 q^0.32 m | Horeni | `waters.rs` |
| Texture carried in patches | Yu and others 2009, 2011 | `ripple.rs`; ours are fixed in a net of place and time instead of tracked particles, so there is no history |
| Two-phase flow maps | Vlachos 2010 | not taken: they pulse, and shear draws them out |
| Net of sunlight on the bed | Wallace | `draw.rs`, by counting rays instead of areas |
| Fork angle near 72 degrees | Coffey and Shaw | delta in `waters.rs` |

## 3. The model

### 3.1 Course

`course.ts` follows the largest flow of `planet-land` through its nested maps: here **one river from 3,400 m to the sea, 290 km, 6 to 358 m3/s**. It writes four grids of ground (6, 40, 330 and 3000 m cells), the tree of lesser streams, and the main stem. `planet.rs` smooths the stem, grows bends where the valley floor is flat, and keeps the result. The ground is then cut to the line, not the line to the ground.

### 3.2 Section, bars, banks

Water is deepest toward the outside of a bend; that bank is steep, the inside rises as a bar of gravel, sorted finer up and outward. Pools and riffles vary the depth along the stream. On steep ground part of the fall is gathered in steps. Shape numbers are OURS.

### 3.3 Flow map: what is kept and what is not

The head H solves `div(T grad H) = 0` with `T = depth^(5/3)`, less in the shelter of stones.

- **Kept: volume.** What enters a cell leaves it. Through five cross-sections with boulders in the way the flow agrees within 6 % (test).
- **Not kept: momentum.** Water behind a stone is slack by rule but does not run back upstream. Jets do not overshoot. Speed is capped at 2.6 times the mean.
- **Steady waves** come from the linear law of a stream over an uneven bed, solved by Fourier transform for six speeds and read by the local speed. V shapes, waves behind sills and the smooth hump before a rock follow from one formula, for any gravity and tension. *Approximate:* one direction and one depth for the map; heights are bent under a limit.
- **Foam** is born where the stream outruns its own waves (Froude number), where waves are too steep and where fast water meets slow. Each cell looks back along the stream and adds what was made there, thinned by age.
- Outside the map the speed comes from the section alone, and foam fades out.

### 3.4 Surface

| Part | How | State |
|---|---|---|
| Ripples | four square tiles of random waves, 2.4 m down to 5 mm, moving by their own dispersion | exact for the tile |
| Laying them | four corners of a simplex net in (x, y, time); each patch has one drift, one turn, one life; weights divided by the root of their summed squares | spread of slopes kept within 15 % (test) |
| Boils | smooth discs with a ruffled rim, 1.9 depths apart, carried the same way | OURS |
| What a pixel cannot show | becomes roughness for the glint and the mirror | - |
| Foam pattern | the lace of `planet-water`, whose white share is exact, carried in the same patches | - |
| Wind | lanes and cat's paws on still water | noise, not the shared wind yet |

### 3.5 Falls

`Drop` holds lip, width, height, speed and flow per metre. For a point of the sheet: time of fall `tau = sqrt(2 f / g)`, moment of birth `t - tau`. The pattern is a function of place along the lip and moment of birth only. A test follows clots down and finds them again. Mist is drifting seeded density near the foot, with a bow at 42 and 51 degrees that appears only when the sun is behind the eye.

### 3.6 Light

Exact: Fresnel, refraction, loss with depth, conservation of ripple slope. Approximate: light scattered in the water (two-flow law, one shadow ray), single scattering in mist with a term for the rest, sky in three colours. Not done: light in more than three bands. The record of `planet-water` holds properties, so a band change needs only its table; near infrared water would then be almost black (see that module).

## 4. Kinds of water

One code; each row is a record of numbers plus, where the ground is special, a closed form for it. Same call: `sh shot.sh OUT KIND-SPOT`.

| View name | What | Cause that makes it so | State |
|---|---|---|---|
| `planet-*` | the solved river, orbit to hand | the land model | good |
| `torrent`, `peat` | step-pool stream; brown moor stream | slope 4.5 and 1.2 %, big stones | good; steps do not form boulder ribs by themselves |
| `gravel` | clear pool-riffle river | slope 0.45 % | good |
| `braided` | glacial threads on a gravel plain | nine courses share one plane of water; the flow map divides the water | good from above; foam a little too eager |
| `lowland`, `flood` | slow meanders with cut-off lakes; the same river 2 m higher | bend growth; one number, `stage` | good; flood water between trees does not swirl round trunks |
| `canyon` | river cut into hard and soft beds | bed table | good; upper walls a little streaked, as one height holds the wall |
| `plunge`, `curtain`, `cascade`, `stepped` | falls | drop, width, count, flow | good |
| `lake`, `tarn`, `crater`, `salt` | mirror with wind lanes, small tarn, crater lake, salt lake with rims | still water at one level | lake good; crater and tarn not judged at full size |
| `pond`, `bog` | floating leaves; dark pools | life, shelter | pond good; bog not judged |
| `frozen` | shelf ice, snow, floes, open middle | frost by speed: the slow edge freezes first | fair |
| `hot` | travertine pools | lime grows where water runs thin over a rim | good; pools are level sets of a slope, not a growth run |
| `marsh` | tidal creeks | drainage of a flat | good from above; the tide does not move yet |
| `delta` | forking arms, marsh, plume | arms fork and share the water at each fork | good from orbit |
| `dry` | sand and mud bed | `stage` below the bed | fair |
| `titan` | methane over rounded ice | gravity 1.35, tension and weight of methane | fair: light too even |
| `mars` | old channel with ripples of sand | gravity 3.71, no water | good |

**Not built:** thin lake ice with cracks and bubbles, underground springs, ice jams, driftwood beyond a few logs, reeds that bend in the current, undercut banks as true overhangs, two streams of different colour meeting.

## 5. Cost

Map reads for one water pixel, counted over a 3024 x 1890 frame (`count=1`). A ripple or foam read is one filtered read. A flow read is one filtered read of two texels of four 16-bit numbers.

| View, water in the frame | Setting | Ripples | Foam | Flow | Sum |
|---|---|---|---|---|---|
| River bank, 29 % | 0 reference | 10.2 | 1.8 | 12.1 | 24.1 |
| | 1 default | 4.7 | 0.9 | 6.2 | 11.8 |
| | 2 cheap | 2.5 | 0.6 | 3.8 | 6.9 |
| From 90 m up, 31 % | 0 | 5.4 | 0 | 9.2 | 14.6 |
| | 1 | 2.6 | 0 | 5.1 | 7.7 |
| | 2 | 1.6 | 0 | 2.6 | 4.2 |

- *Default* lets go of patches with small weights (smoothly, so none pops) and of bands too weak to see. *Cheap* keeps fewer patches, turns the finest band into roughness and drops the boils.
- **Most reads of the flow map are the drift of each patch.** They need not be: drift changes only when a patch is born. A table of patches (net cell to drift, turn, offset; 64 x 64 x 2 cells of 8 bytes, 64 kB) filled once a frame leaves about 2 flow reads, so default falls to about 8 reads (DERIVED, not built).
- Water over half of the frame is 2.9 M pixels: default 34 M reads, about 23 M with the table. Light adds per pixel one bed read behind the surface, one mirror ray (screen or page march of some 12 steps, near water only), one dome read and about 250 operations (estimated from the code).
- **Falls:** the reference marches up to 90 steps a ray with a second density look toward the sun, 7 noise values each. Live: 16 steps at half rate with two noise maps read in (lip, birth) and light stored along the fall: some 40 reads a covered pixel. This is the dearest part and is the one most likely to miss the budget when it fills the view.
- **4 ms target:** plausible for rivers and lakes by these counts, unproven. Nothing was timed on a graphics card.

**Memory:** ripple tiles 4 x 256^2 x 8 bytes with mips 2.8 MB; lace 1024^2 x 4 bytes with mips 5.6 MB (shared with the sea); flow map 512^2 x 16 bytes 4.2 MB for each stretch near the eye, one or two at a time; course 40 bytes a point, 290 km at half a width apart about 0.4 MB; net of light 512^2 x 1 byte.

**CPU, this machine (4 threads):** flow map 0.5 to 0.7 s, in the background, once for each stretch. Ripple tiles: 12 transforms of 256^2 a frame, about 31 M operations; on the GPU this is the sea's own pass.

**Quality against cost:** the same frame at the three settings is in `settings/`. Against the reference, default has the same brightness and contrast within 0.1 %; cheap has the same brightness and 2.3 % less contrast. In stills **cheap still looks right**; in motion only the reference was drawn, so default is the safe choice until cheap has been seen moving.

**Motion, measured in the clips:** the change from one frame to the next is even (8.2 to 8.9 and 9.3 to 10.3 of 255), so nothing pops; mean brightness stays within 0.3 and 0.8; no later frame comes back to an earlier one. Matching blocks between frames of the river finds the pattern moved 1 to 2 pixels a frame along the stream, more in near water, where 1.2 m/s asks for about 2 pixels at 3 m.

## 6. What must be built for the live renderer

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Distance | Depends on | Cheapest; better |
|---|---|---|---|---|---|---|---|---|
| Courses | `course.ts`, `planet.rs` | a worker step after the land maps; keyed by planet and basin; handed to the page baker | land maps, seed | 40 B a point | once | all | `planet-land` | L9 stem only; every stream over 1 m3/s |
| Ground cut to the course | `stretch.rs` `base` | same function in the page baker, **before** gullies and stones | course | none | 1 nearest-segment search and 12 noise reads a texel, once | texels under 1/6 width | pages | no pools; with bars and steps |
| Thin rivers | `Course::share`, `Threads` | coverage plane in the page | course | 1 B a texel | once a texel | texels over 1/6 width | pages | - |
| Flow map | `flow.rs` | WASM worker, two maps in use, crossfade as the eye moves | ground page, stones, flow | 4.2 MB each | 0.6 s of 4 threads in the background | under 100 m | pages, stones | no steady waves; six speeds |
| Water surface | `Skin::at` | height page near the eye as for the sea, slopes in the light pass | flow map, tiles | 2 x 512^2 x 8 B = 4 MB | 0.5 M texels x 12 reads | under 60 m | `planet-ocean` tiles | normals only; true shape |
| Patch table | - | small compute pass | flow map, time | 64 kB | 8 k entries a frame | under 1 km | flow map | - |
| Light | `planet-water`, `draw.rs` | bed colour and depth behind the surface, mirror ray, glint, net of light | pages, dome, light list | net 0.25 MB | section 5 | all | architecture 2.8 | dome only in the mirror; ray for near banks |
| Wet margin | `draw.rs` | one line in the ground pass: height over the river's level | course level | none | 3 operations | under 200 m | pages | - |
| Falls | `Drop`, `mist` | volume primitive in the existing march, half rate | drop record | two 256^2 maps | section 5 | under 3 km; farther a white strip of the page | march | sheet with moving opacity; marched strands |
| Rock face behind a fall | `waters.rs` `face` | use `planet-land/walls.ts` with these beds and joints | rock record | none | as walls | under 500 m | walls | - |
| Plume | closed form in `delta` | silt as a plane of the water page, **shared with the sea** | mouths | 1 B a texel | 1 read | all | `ocean-2` | - |
| Ice | `frozen` | a state of the surface page: ice share, thickness, snow | climate | 1 B | 1 read | all | climate, `ocean-2` ice | - |

No second tree and no separate renderer. New on the frame: the river's height page, which can share the sea's pass, and falls as march primitives.

**Build order.** 1 Courses and coverage in the pages; this alone ends the dashes. 2 Ground cut to the course. 3 Flat water with real depth, bed and mirror. 4 Flow map and patches. 5 Foam. 6 Falls. 7 Mouths together with the sea job. 8 Ice.

**Asked of others.** `planet-land`: write the course before wearing the finest map, so the fine map starts from the right bed (today the ground is cut afterwards, which leaves small steps at the edge of a flood plain). `ocean-2`: at a mouth both sides read the same silt, current and level; its waves should shorten against the river's current. `planet-weather`: rain gives `stage`. `living-ground`: plants in the current should bend with the flow map.

## 7. Tests

`cargo test --release` (17, all pass): flow carried through a hydraulic section; depth against flow; slowest ripple 0.23 m/s; weak gravity widens and slows; nearest place on a course; **a thin river keeps its water within 20 % at any pixel size and its line has no gap**; bends grow; distance to the planet's river has no step; Fourier there and back; volume kept by the flow map; slack behind stones; standing waves of the right length and only downstream; slopes of unit spread; ripples carried by the flow with no jump; falling water followed from the lip; bubbles never darken any water.

Not tested: the join of flow map and section outside it; the delta's sharing of water; foam amount against measurement (none found).

## 8. Rounds

| Round | Worst faults seen | Cure |
|---|---|---|
| 1 | surface like felt; no plants; no far land | finest band calmed; `living-ground` plants; the planet's own river |
| 2 | square patches of turf; lakes without a far shore; salt like thorns; foam everywhere on the braids | gravel rule blended through the bend; ground made as far as each kind needs; lower ridges; foam only from fast, deep enough water |
| 3 | cliff like a garden wall; river in the delta too small to see; Titan yellow and glaring | the rock face as its own sheet with beds, joints and moss; a great river's flow; light and stones toned down |
| 4 | straight stripes in the fall; black blocks in milky water; delta fields like cloth | upright pieces of the river surface skipped; light from the water kept under bubbles (test added); finer fields |
| 5 | comb of teeth on travertine rims and floes; hand view on dry stones; overcast pictures black | rim height made continuous; view looks for 20 cm of water; stray-light limit follows all light, not only the sun |

Small sheets of rounds 1 and 2 are in `rounds/` on the images branch.

**The brief's faults:** 1 dashes: ended, with a test. 2 delta edges and lumps: ended from orbit. 3 plains and fans: bars, banks and plants are there; alluvial **fans were not touched**. 4 travertine: no longer a cartoon; **karst was not touched**. 5 flat water: ended.

## 9. What still gives it away

1. **Nothing was compared with a photograph.** Do this first.
2. Far woods outside the plants' reach are spiky cones; from the bank they stand beside real trees.
3. Foam on moving water is a carried pattern that thins with age. It does not wind up in eddies, and water behind stones does not run back.
4. Water in the falls is one white. Real sheets are green glass near the lip, and drops separate at the foot. Light inside is one shadow look.
5. Banks are height fields: the outer bank cannot overhang, and roots do not hang out of it.
6. Gravel lies evenly on a bar; real bars have ribs, lines of drift and lobes at the downstream end.
7. Ice floes have scalloped sides where the sheet of points is too coarse; shelf ice lacks pressure cracks.
8. Travertine rims are all one height; real terraces mix great and small basins.
9. Titan's light is too even, and nothing shows how slow its waves are but the motion.
10. Overcast skies are plain grey, without cloud shapes; `planet-clouds` should give them.
11. Ground beyond the plants is one green.
12. Clips are short and small (806 x 452, two seconds), without motion blur, so fast water flickers a little as film without a shutter would. The sampler adds some grain. A torrent clip was started and not finished.
13. No picture in near or thermal infrared was made. The brief for all objects asks for them; water is ready for it (properties, not colours), but the ground, sky and plants used here are three-colour.

**Next pass, in order:** photographs; back-flow and foam lines in eddies; glassy lip and separate drops; bar forms; overhanging banks; lake ice; springs, karst and fans; bands.

## 10. Downloads to ask for

Access to the hosts listed in `planet-rivers-sources.md`; photographs of rivers from orbit, air and bank with known flow; one lidar tile of a gravel river to measure bars and stones against.
