# Planets in Rosse: one system in the live renderer

**Status: accepted plan, 23 December 2026.** A design. Nothing in it is built yet unless it says so.

**Paths** are relative to the repository. A path on another branch is written `branch:path`, for example `cloud/ocean-2:photoreal/tools/objects/planet-water/src/lib.rs`. `spectrum/` stands for `photoreal/src/photometric/physics/spectrum/`, which is today only on `backup/full-spectrum`.

**Labels on numbers.** MEASURED (and where) · COUNTED (by a prototype) · DERIVED (arithmetic) · TARGET (a wish that nothing has shown yet).

**Fixed rules this design follows**

- One pipeline, with modes as parameters, and one octree for everything.
- Detail follows angular size on screen, never distance. The optics limit is a parameter.
- Everything is procedural. Causes come before looks: conditions, history, state, material, picture.
- Maps of a planet are made on the CPU in the background and cached. Nothing is simulated while drawing.
- Portable WGSL. Rays may be curved. Nothing pops, flickers or visibly settles, and resolution is not simply dropped.
- Everything works in every wavelength and view mode.
- Sunlight is worked out at every point, for any number of suns.
- Goal: 60 frames a second at 3024x1890 on an M3 laptop, about 17 ms a frame.

---

## 0. In short

1. A planet is one more **system in the one octree**, cut by direction and height. Ground pages, overhangs and plant cells share its key, pool and residency.
2. CPU workers make causes, the GPU bakes **state** (never colour) into pages, and the frame lights what is visible.
3. **One light function**, `light_at(point, source, nodes)`, serves ground, sea, leaves, air, cloud, rings, moons and climate.
4. **One band contract**, the galaxy's. The CPU does all spectral sums; the shader sees a few numbers per channel. Changing band touches no page.
5. Planet passes leave one **layer** (light, share let through, distance) that the galaxy's march, stars and sky combine with.
6. **The galaxy seen from a planet is stored, not marched each frame.** Nearly every planet is seen from inside a galaxy, where the full march is far too slow. This is what makes 60 frames a second possible, so it comes second in the build order.

---

## 1. What exists

### 1.1 Branches

| Branch | State on 23 December 2026 |
|---|---|
| `backup/full-spectrum` | The galaxy's band code. On an older base; live is 117 commits ahead, so it must be ported |
| `cloud/endless-zoom` | Nested frames merged onto the live head (9c36557b). This is what to land |
| `cloud/ground-history` | Shared ground core, operators, page maker, interface document. **Adopted**, with changes (2.7) |
| `cloud/ocean-2` | The sea in Rust, with one water module for all liquids. **Adopted**, with changes (2.8) |
| `cloud/planet-clouds-4` | Clouds grown from thermals, flowing fog, anvils, lee waves. Still being worked on |
| `cloud/dark-matter-view` | One mass formula for dark matter. **Adopted** (2.4) |
| `cloud/sky-light` | Has planet-air-2 merged in; no work of its own seen yet |
| `cloud/many-suns` | Not on origin yet. Starts from section 2.5 and may improve it |
| `cloud/giant-descent` | Code, but no document of its own |
| `planet-climate`, `planet-kinds`, `planet-plants`, `planet-moons` | Not on origin |

No planet shader has been timed on a graphics card.

### 1.2 What to carry over

Tools live under `photoreal/tools/objects/` on each branch.

| Branch | Take | Leave |
|---|---|---|
| `planet-speed` | The only GPU code: local frame, cone start, exact trace, cloud columns, star-depth volume, sea mesh | Its own page owner, 15-frame fade, colour in pages, light in 16 cd/m2, its single `star` uniform |
| `endless-zoom` | `photoreal/src/rosse-core/frames.ts`, origin-relative march | - |
| `backup/full-spectrum` | `spectrum/{domain,band,passband,opacity,freefree}.ts`, custom bands, on-screen notes | Its older galaxy changes, unless wanted for themselves |
| `planet-air-2` | Harmonic light solver, bent rays, shadow-top map | Star width baked into the table |
| `one-world-2` | Per-point light in `march.rs`; shadow maps for the star's two edges in `ground.rs`; star ladder design | Baking for each shot, hand weather fixes |
| `planet-land-2` | Nested erosion, joins with 0 difference (its own CPU test), `det.ts` | `World.kind` branches |
| `ground-history` | World, rock, place, conditions, laws, history, operators, state | RGB in the state; one sun; pages worn alone (2.7) |
| `terrain-shared` | `face.ts`, `floor.ts` | `forest.ts`, `edge.ts` |
| `land-kinds` | Mineral optics, plant climate boxes | 17 camera-centred tiles, typed cracks and coats |
| `landforms-*` | Sand, glacier, meander and lava solvers | Their viewers, fire mixed in RGB |
| `ocean-2`, `planet-wind` | Water module, spectrum, patches, foam, surf, light under water, wind interface | Its own sky and sun, RGB tables |
| `planet-clouds-4` | GCM, weather, columns, cyclones, grown clouds, fog, star-depth method | Python air export |
| `planet-weather` | Wetness along the wind, hollows, bow table, drop laws | Limits set by distance |
| `living-ground` | Grower, shared shoots, far cells, leaf light | 80 m, 480 m and 2.5 km rules |
| `rings-ice`, `planet-giants`, `giant-descent` | Ring table, block of pieces, decks from the record, blended flow | Per-pixel piece tracing, nested CPU light grids |
| `planet-surfaces` | Pages on cube faces, craters, heat model for airless ground, Planck glow | Spectra without a source |
| `live-observer` | `observer.wgsl` for bent and turned rays | - |

### 1.3 Disagreements and rulings

| Quantity | Clash | Ruling |
|---|---|---|
| Length | km, m, scene units | CPU in metres, doubles. Planet shaders in km from the point under the camera. Only `frames.ts` converts |
| Height zero | Sea, mean radius, page mid, -35 m, a pressure | Reference ellipsoid (2.10) |
| Axes | Most use +z spin; giants a pole vector | +z spin, longitude from +x to +y |
| Climate | Six definitions, from mm/day to m/yr | One `ClimateMap`, SI |
| Wind | GCM, seeded belts, `windEast`, `World.gust` | GCM feeds `planet-wind`; all read that |
| Star | One direction everywhere | `LightList` |
| Wavelengths | 4, 7, 8, 10, 12, 16, 31, RGB | `Passband` and `NodeSet` (2.4) |
| Spectral unit | Galaxy: cgs per Hz. Planets: W m-2 sr-1 um-1 | Per Hz, converted only in `spectrum/domain.ts` |
| Liquids | Two records: `ground-history` (freezing, vapour, dynamic viscosity) and `planet-water` (index, tension, kinematic viscosity). Methane density is 450 in one, 550 in the other | One `Liquid` (2.8) |
| Water optics | Older versions in three branches | `planet-water` replaces them all |
| Wet darkening | Two laws | One: pores plus surface film |
| Noise | At least five mixers | One `noise3` in `photoreal/src/rosse-core/`, seeds from the live `pcg4d` |

---

## 2. Parts and contracts

```
record, orbits -> crust, first climate -> land -> climate -> nested land       CPU, background, cached
                                                    |          |
                                              weather flow   conditions -> history -> ground state
GPU, a few a frame     cloud columns, star depth <--+                              +--> page bake
                       sky tiles (the galaxy behind)

LightList + NodeSet + ViewMode ---> every pass below
per frame   raster + trace -> surface light -> cloud, air, rings -> LAYER -> sky tiles, stars, optics
```

### 2.1 Where code lives

| Place | Holds |
|---|---|
| `photoreal/core/` | New Rust crate: record, orbits, climate, land, history, weather, air solver, water, plants. WASM now, native later |
| `photoreal/src/photometric/body/` | Records, worker host, baker, passes, light list |
| `photoreal/src/photometric/physics/spectrum/` | The galaxy's band code, plus `substance.ts` and `nodes.ts` |
| `photoreal/src/shaders/photometric/body/` | Shared WGSL. `light.wgsl` is the only file that may ask where a sun is |

Workers are several single-threaded WASM instances, each doing whole jobs. Results then cannot depend on thread order.

### 2.2 Ownership

| Part | Owns | In -> out | Runs | Must never |
|---|---|---|---|---|
| Record, orbits | Constants, seed, places of all bodies at time t | seed -> `BodyRecord`, positions | CPU | Hold a look or a derived value |
| Climate | Temperature, rain, wind statistics, cloud cover, stored flow | record, land, `LightList` over time -> `ClimateMap`, `FlowSet` | CPU, once a world | Run while drawing; assume one sun |
| Land | Height, drainage, water, ice, silt | record, climate -> `LandMap` | CPU, disk cache | Read the camera |
| Ground history | Conditions, episodes, ground state | world, rock, place -> state maps | CPU, per page | Name a planet or landform |
| Surface pages | Height, shares, pores, cover, heat departure | state maps -> page | GPU bake | Know camera or band |
| Substances | Optical constants by wavelength, with sources | `Passband` -> channel numbers | CPU | Hold RGB, or fill a gap silently |
| Water | Waves, foam, liquid optics | wind, depth -> raster, light terms | CPU plan, GPU | Decide where land is |
| Plants, scatter | Which plant or stone stands where, shapes, far cells, gaps by direction | climate, state -> instances, cells | CPU grow, GPU cull | Change height; be placed by camera |
| Air | Gas and haze tables **per unit starlight** | record, nodes -> tables | CPU solve, GPU view table | Hold a star's size or direction |
| Clouds, weather | Water, ice, drop size, rain, wetness now | flow, land, time -> columns | GPU columns and march | Store opacity |
| Lighting | `LightList`, `light_at`, horizons, star depth, sky dome | sources, covers -> light | mixed | Be copied elsewhere |
| Sky tiles | The galaxy seen from here | same march, by direction -> stored tiles | GPU, a slice a frame | Differ from the full march beyond test 1 |
| Far form | Phase table per unit starlight, disc | globe pages -> table | CPU | Be tuned apart from the globe |

### 2.3 Climate order

One pass, no iteration:

1. Crust and bare height.
2. Coarse heat balance and a 64x32 GCM.
3. Globe erosion.
4. **The** GCM, 192x96, on that land. Everyone reads this one.
5. Nested land maps.
6. Conditions and ground history.
7. 16 snapshots of the weather flow, 6 h apart, blended as flow and never as pictures.

Heating is the sum over the light list, averaged over the orbits. Each star is absorbed by its own spectrum, so a red star warms ice more than a white one. With several suns there may be no simple year: keep a long mean and the two strongest cycles.

Orbits are nested pairs in closed form. Only stable layouts are made (Holman and Wiegert 1999 for pairs, a published rule for triples; neither was read for this document).

### 2.4 Bands and view modes

**The galaxy's contract holds in form, not in content.**

| From `spectrum/` | Use for planets |
|---|---|
| `Passband`, `topHat`, `channelBand` | As is. Range 100 Hz to 1e20 eV |
| "The shader never sees a wavelength" | As is |
| `Basis` (measured, theory, extrapolated), `Sourced` | As is, plus `recalled` (typed from memory) and `missing` |
| `ChannelNote`, `noteText` | As is; planet gaps join the same on-screen note |
| Split a band whose extinction varies more than 2 times | As is; this is what nodes are |
| `channelTransport` | **Does not fit.** It describes interstellar dust and gas per hydrogen atom. Add a sibling, `substanceTransport` |

```ts
interface Substance {                    // rock, soil, liquid, ice, leaf, gas, haze, drop
  id: string;
  optics: Sourced2D[];                   // n,k or reflectance and transmittance against wavelength, each stretch with its source
  density: number; conductivity: number; heatCapacity: number;
  grains: number[];                      // m; members that differ only in grain size
  liquid?: Liquid;                       // 2.8
  lines?: LineSet;                       // gas bands
  elements?: Record<string, number>;     // make-up, for X-ray
}
interface NodeSet {                      // at most 4, or at most 8 (pipeline constant)
  passband: Passband[];                  // one per channel
  weight: number[][];                    // channel x node
  scale: [number, number, number];       // reference brightness per channel
  notes: ChannelNote[];
}
function substanceTransport(s: Substance, nodes: NodeSet): NodeOptics   // reflect, transmit, absorb, scatter, g, emissivity per node
```

- **Nodes.** Eye-like looks use 429, 473, 561 and 627 nm. A narrow survey band uses one node a channel. A band crossed by gas lines uses two or three opacity groups a channel. One mean fails there: in the galaxy, a mean over the hydrogen edge came out 17 times too opaque (`spectrum/DESIGN.md`).
- **Unit.** Light per Hz over `scale`, one number per channel: the larger of a sunlit white card and the warmest ground's glow. March, stars and layer all use the same three numbers.
- **Why a scale per channel.** `photoreal/src/shaders/photometric/packed-light.wgsl` shares one exponent between three channels. A frame of visible, thermal and radio would lose its weak channel.
- **More than three bands.** Each extra three channels need another `layer_light` and `layer_through`, 8 bytes a pixel. Geometry, pages and shadows are shared.

**What each part does by band**

| Part | Reflects, scatters | Glows |
|---|---|---|
| Rock, soil | Mineral spectra, grain, wetness | Planck x (1 - reflectance) at skin temperature; radio from some way below the skin |
| Leaves | Dark in red, bright in near infrared, dark at the bands of leaf water. They also let near infrared through | Close to air temperature |
| Water | Surface from the index, body from absorption; nearly black in near infrared | At sea temperature; radio by roughness and salt |
| Snow, ice | Darkens in near infrared as grains grow | Planck |
| Haze, cloud | By drop size; clears at waves much longer than the drops | At the temperature of its height |
| Air | Gas scattering and bands | Same; airglow and aurora as lines |
| Lightning, lava, fire | - | Lines and Planck |
| X-ray, gamma | Star X-rays off bare ground by make-up; air is opaque high up | Aurora; cosmic rays on ground and air |

Roughness also depends on wavelength: bumps much smaller than the wave do not count.

**Skin temperature** = climate mean + daily wave + `heat`. `heat` is the page's departure from the smooth wave. It is made in the horizon pass from the light of the last day at eight times, all suns, with a coarse 16-direction horizon. Ground that has just left a shadow therefore stays cool. Steps are about 0.5 K and need dither. The check is the heat equation for airless ground in `planet-surfaces`.

**What is kept and what is redone**

| Stored thing | One per sun? | Band change | Suns move |
|---|---|---|---|
| Land, climate, history, state pages | no | **nothing** | nothing |
| Horizons | yes | nothing | page renews each half degree of azimuth |
| Heat departure | no, summed | nothing | with the horizon |
| Cloud columns, waves, plants | no | **nothing** | nothing |
| Star depth (water and ice columns) | yes | nothing | rolls, a few slices a frame |
| Substance table, page `rest` rows | no | rebuilt, kilobytes | nothing |
| Drop and haze phase tables | no | read from a size library | nothing |
| Air tables | **no**, per unit starlight | solved again | nothing |
| Air view table | no, summed | one pass | each frame |
| Sky dome; far phase table | no, summed; no | remade | dome a few times a second; nothing |
| Sky tiles (galaxy) | no | **marched again** | nothing |

**Cost of a band switch.** Ground and cloud need one small upload. Air takes about 0.5 s on four cores for 4 nodes and 1 s for 8 (DERIVED from the branch's 2 s for 16). Sky tiles are the dearest part (3.5). The old picture stays until everything is ready, then changes in one frame. Air for the presets is solved ahead.

**View modes** are one `ViewMode` uniform, with no separate shaders.

| Mode | In planet passes |
|---|---|
| Bands, composites | `NodeSet` |
| Dark matter | The picture is the column of dark mass along the ray, from the one formula in `cloud/dark-matter-view:photoreal/src/photometric/physics/dark-matter.ts` (`bodyColumn`). Ordinary light has weight 0 and `through` is 1, because a planet does not hide dark matter. Planets add no term of their own |
| Lensing, observer effects | `ray_leg` returns plain or bent paths (3.6). Haloes bend light with the same list of mass terms |
| Raw | Reconstruction off. Clouds then show one sample a block: honest, but blocky. A still raw frame may march every ray |
| Camera looks | Existing optics and look passes; planets know nothing of them |

### 2.5 Light

This contract is the starting point for `many-suns`, which may improve it. No second version may exist beside it.

```ts
interface LightSource {
  id: string;                        // the order of the list never matters
  position: Vec3d; radiusM: number;  // body frame, metres; direction and width are derived at each point
  flux: number[];                    // per node, at 1 AU
  limb: [number, number][];          // limb darkening per node
  shape: { axes: Vec3; tilt: Quat } | null;       // stretched star, disc
  kind: 'emits' | 'reflects';        // a moon or giant: flux from its own light_at and phase table
}
interface Cover { bodyId: string; position: Vec3d; radiusM: number; air: LimbTable | null; ring: RingTable | null }
```

```wgsl
struct Lit { dir: vec3f, width: f32, light: NodeVec, share: f32 }   // dir: middle of the part still seen
fn light_at(p: BodyPoint, src: u32, fp: f32) -> Lit                 // all nodes of the band set at once
```

`light = flux / distance^2 x passage(air) x share(disc)`. Nothing else may ask for a sun.

**From one star to a list.** `planet-air/src/air.rs` (planet-air-2) averages passage over the star's face in 15 slices and stores it, with the star's radius inside the table and no limb darkening. `one-world/world/src/march.rs` (one-world-2) multiplies that by a mountain share and by cloud depth. Both hold one `Scene.s`. The changes:

1. `Scene.s` becomes a loop over the sources that can reach the point.
2. The passage table is baked for a **point** of light at a height and angle, so all stars share it.
3. The star's width moves into `light_at`, as strips.
4. Star depth and horizons exist once per detailed source.
5. A `LimbTable` (bend and passage by closest height) serves rays that graze a planet's air from outside. A moon in shadow then turns red by the same call.

**The share: eight strips.** Cut the star's disc into eight strips. In each, subtract the covered stretches: moon, planet, companion star, horizon, ridge, near leaf. Overlaps are joined first, so nothing is removed twice. Limb darkening has a closed form along a strip. Near the horizon the strips lie level and each reads its own passage, so the low red half goes first. Elsewhere they run along the line between the star and its main cover.

Largest error in the share seen. MEASURED in a small CPU check: 300 random cases each, linear limb darkening 0.6, against 1200 strips.

| Case | 8 strips |
|---|---|
| Moon about the sun's size | 0.009 |
| Companion twice the size | 0.003 |
| Cover 0.3 of the size | 0.026 |
| Thin crescent, relative | 0.028 |
| Two covers at once | 0.034 |
| Strips not lined up with the moon | 0.054 |
| **Multiplying two shares instead** | **0.19 to 0.20, too bright or too dark** |

So a plain product must not be used where solid covers overlap. The error does not fall evenly with the number of strips. Covers under 0.15 of the star's size use area times local brightness (not tested).

**Leaves in front of the sun**

| Leaf width over the sun's blur (sun's width x distance from leaf to point) | Treated as |
|---|---|
| Large: near leaves | **Covers.** Each is an ellipse with a closed-form chord in every strip, so overlapping leaves join correctly. Take the 16 with the largest angle, found by walking the plant cells toward the sun |
| Small: far crowns | **A share by direction.** Each plant cell stores how much of its leaf area faces each direction and how clumped it is. Passage = exp(-facing area along the ray x clumping) |
| Between | Both, blended by the ratio. A leaf leaves the cell's share as it becomes a cover, so none counts twice |

- Small gaps then throw round spots of light, and crescents during an eclipse, with no special case.
- A leaf is not black: it passes some light of its own colour, and much in near infrared. That is added as soft light, not as part of the disc.
- When the camera looks at the sun, leaves are drawn in the raster pass and cut the sun pixel by pixel. The glare follows what is left.
- In coarse pages the crown's mean share for the sun's height goes into the page's darkening, so a wood seen from orbit keeps its shade.
- Leaf chords cost up to 16 x 8 tests, only at points under near leaves. The cost on a graphics card is unknown.

**Cloud in front of the sun.** The sharp disc dims by exp(-depth), while light scattered slightly forward makes the bright ring round it. Pixels on or near a resolved sun are marched one by one, not 1 in 16, so a cloud edge crosses the disc cleanly. Cloud and rings are thin covers, so they multiply the share.

**Cheap in the usual case.** The CPU lists, per page and block of air, which covers can touch which source. With none, the share is 1 or 0 and no strips run.

**Later light in an eclipse.** The air tables assume even lighting. Under a moon's shadow the later light is multiplied by the share averaged over about 100 km (a guess, to be checked with the solver). That gives a dark sky with a lit ring along the horizon.

**Drawing the sun.** A resolved sun is a body in the layer, shaded by limb darkening. Moon, ridge, leaf and air cut it per pixel. Glare comes from the existing telescope pass, so it changes shape with the crescent. An unresolved sun is a point star times its share.

**Ranking.** By light at the place **in the current channels**, so a faint red companion can lead in infrared.

- The strongest two are *detailed*: full horizons, star depth and near leaves. The number is a setting, not a branch.
- Others get coarse horizons and coarse star depth. In air and cloud they are summed into one small light volume.
- Weights cross over smoothly, and no source is dropped.

**Growth with suns** (DERIVED; ground filling the screen, 5.7 M pixels)

| Suns | Ground reads a pixel | Millions | Reads a cloud step | Shadow data, MB |
|---|---|---|---|---|
| 1 | 3 | 17 | 2 | 49 |
| 2 | 6 | 34 | 4 | 98 |
| 3 | 9 | 51 | 5 | 103 |
| 6 | 18 | 103 | 5 | 116 |

A read is passage, horizon or cloud depth. A detailed sun holds 25 MB of horizons and 24 MB of star depth (planet-speed's size). A coarse sun holds about 1.6 + 3 MB. TARGET: a second sun costs at most 1 ms, each later one at most 0.3 ms.

**Discs and nebulae.** An accretion disc fits this record while it looks small: an ellipse with its own strip brightness. Close by, it is split into patches. A **nebula does not fit**, because it fills too much sky for a disc share. It goes into the sky dome, nine numbers per node, with the galaxy's light. The source record is the same; its angular size decides which path reads it.

### 2.6 Maps

**BodyRecord** (SI, doubles): seed, mass, radius, flattening, spin, orbit parent, age, heat flow, tides, rock layers, volatiles, gases and aerosols, life, rings, magnetic field, optional ground lights (off by default). Everything else is derived once, in `derive(record)`.

**ClimateMap**, 6 x 128^2, 16 bit: mean temperature and its swings (K); rain, snow and evaporation (kg m-2 yr-1); mean wind and strong friction speed (m/s); steadiness, cloud cover, humidity; hours in the frost-cracking range.

**LandMap**, 512^2 cores at levels 3, 6, 9 and 12, 8 bytes a cell: height, drainage area, water level, ice, silt, erosion rate, rock column.

**CloudColumn**, 1024^2, for low or deep, middle and ice layers: base, top, **water or ice content (g/m3), drop or crystal size (um)**; also rain, kind, top slope, velocity. Star depth stores water and ice columns over size, and nodes turn them into depth. Radio absorption follows mass, not mass over size, so it uses the layer's mean size.

### 2.7 Ground: the `ground-history` contract, adopted

The CPU side of the ground **is** the interface in `cloud/ground-history:photoreal/docs/objects/ground-history.md`. The separate `State`, `Episode`, condition and operator lists of earlier drafts of this plan are gone.

| Taken as it is | From |
|---|---|
| `Stone`: what a rock is made of, never its cracks or coats | `stone.ts` |
| `Spot` -> `conditions()` -> `Cond` | `conditions.ts` |
| Laws, one function each, source beside the number | `laws.ts` |
| `historyOf()` -> `Episode { process, years, then? }`, `live()` | `history.ts` |
| `OPS[process](state, step)`, untouched state when the means are missing | `operators.ts` |
| The ground state: 70 named numbers a place, held at a quarter of the page's resolution | `state.ts` |
| `ground()`: height, material and gloss from the state at any pixel size. It becomes the GPU baker, with this version as its CPU twin | `ground.ts` |

**What must change in it, and why**

| Now | Change | Reason |
|---|---|---|
| Four colours in the state as RGB (`cr cg cb`, `er eg eb`, `dr dg db`, `mr mg mb`) | Substance ids and shares | RGB cannot answer in infrared or radio |
| `ground()` returns r, g, b | Returns shares of the page's substances | The same |
| `World` holds one star (`sun`, `star`), one mean temperature and swing | `World` is filled from `BodyRecord` and `ClimateMap` at the place; heating from the light list | Several suns; one climate |
| Rain in m a year, `gust` typed in | From `ClimateMap` (1 m of water = 1000 kg m-2) and `planet-wind` | One home for each quantity |
| `makePage` wears each square alone: rates come from the centre, edge rows are copied, water stops at the edge | Its wearing runs as one more nested land level, with margins and the four-colour order of `planet-land-2`, and rates at each cell | Neighbouring pages would not meet |
| `Math.exp`, `Math.cos` | `det` versions | Same bits everywhere |
| Its own `hash` and noise from `land-kinds` | The one `noise3` | One noise |

**On the way to the GPU.** State maps are packed to 8 bits: 70 numbers x 17^2 = 20 kB a page (DERIVED). They are uploaded for the bake and then dropped, so the 70 numbers never sit in graphics memory. The worker keeps them.

**SurfacePage** on the GPU: 64^2 used, 68^2 stored, 12 bytes a texel plus 2 per detailed sun.

| Texture | Channels |
|---|---|
| `s_height` rg16float | height from page mid, slope spread left out |
| `s_share` rgba8unorm | shares of four substances from the page's palette; the remainder is `rest` |
| `s_state` rgba8unorm | sky openness, pore space for water, loose cover, heat departure |
| `s_horizon` r16float, per detailed sun | ground horizon toward that sun, radians. Eight bits would step by 0.7 degrees, wider than our Sun |

- **Why shares.** Light sent back is linear in area shares, so filtering and averaging are right **in every band at once**. Grain size works the same way, as a share between fine and coarse members.
- `rest` is the page's own mean of everything beyond four, so its total stays right.
- Tight mixtures and coats are not linear. They are palette entries of their own, made on the CPU.
- What is too small to draw goes into `Lost`: mean height, slope spread, darkening, shares.
- A sun wider than about 2 degrees takes two horizons, one for each side.

### 2.8 Liquids: the `ocean-2` water module, adopted

`cloud/ocean-2:photoreal/tools/objects/planet-water/src/lib.rs` is the one home for light in any liquid. Sea, lake, river, puddle, film on wet rock and Titan's seas all use it. It replaces the water code in `planet-surfaces`, `land-kinds`, `planet-weather` and planet-speed.

**Taken as it is:** what a `Record` holds, the split into absorption, scattering and back-scattering (`abb`), `mirror`, `refract`, `phase`, and the foam sheet whose white share is exact at every footprint (`foam.rs`).

| Now | Change | Reason |
|---|---|---|
| `optics(star_kelvin)` sums 31 bands to sRGB with the star as white | `substanceTransport` gives absorption and scattering per node | Any band, any sun |
| `trans` and `plume` tables in RGB | Not needed for depth: per node, loss with depth is a plain exponential. The plume table is kept per node | Smaller, and exact |
| Tables from 400 to 700 nm, "typed from memory" | Index and absorption from ultraviolet to radio, each with its source | Section 9.1 |
| One index `n` | Index per node | Rainbows, infrared, radio |
| `sky.rs` and `under.rs` read one `sky.sun` | Loop over the light list; nets of light on the bed once per detailed sun | Several suns |
| `Base` as a fixed list of kinds | A substance id | New liquids need no code |

**One `Liquid`** joins the records of `ground-history` and `planet-water`: freezing, critical and triple points, heat of vaporising, molar mass, solvent strength, **density, dynamic viscosity**, surface tension, index and absorption by wavelength. Kinematic viscosity is derived. What floats in it (pigment, silt, brown matter, foam life) is a property of the **place**, not of the liquid. Titan's methane is a mixture record, which settles the two densities.

### 2.9 One home for each quantity

| Quantity | Place |
|---|---|
| Position, unit | `rosse-core/frames.ts` |
| Cell, height datum | `body/chart` |
| Footprint, level | `body/footprint` |
| Constants, spectral units, Planck | `spectrum/domain.ts` |
| Any optical constant | `spectrum/substance.ts` |
| Light in a liquid | the water module |
| Where a sun is, how much arrives | `body/light` |
| Temperature now | `skin_temp` in `body/heat` |
| Ground height | `land_height(d, fp)` |
| Conditions, laws, history, ground state | the ground-history core |
| Wind; wetness | `planet-wind`; `weather.wetness` |
| Dark mass, halo bending | `dark-matter.ts` |

### 2.10 Height

Metres above the record's ellipsoid: sea level where there is a sea, mean radius on dry worlds, 1 bar on giants. The erosion solver's low sea stays inside the solver. The mean height gained by finer maps is applied only in `land_height`. Cloud bases use the same zero.

### 2.11 The layer

This is all the galaxy sees of a planet.

| Buffer | Bytes a pixel | Meaning |
|---|---|---|
| `layer_light` | 4 | three channels over `scale` |
| `layer_through` | 4 | share passing per channel, coverage |
| `layer_dist` | 4 | km along the ray; 0 = none |

---

## 3. In the octree and the frame

### 3.1 Body system

- A `VtSystem` gets a chart flag: six cube-face roots and cells `(face, level, i, j, k)`, with k in height. Ordinary cells do not work: an 8 km peak shifts sideways by up to 5.7 km against its page (DERIVED), while a level-12 cell is 3.1 km.
- Nodes, pool and residency stay the same code. `VtNode` needs one word for the surface slot; check first that a spare one is really unread.
- planet-speed's hashed page table stays as a fast lookup, written only by the tree.
- Levels past about 12 need origin-relative cell finding (`photoreal/docs/objects/nested-frames.md` on its branch). The finest Earth page is level 25, about 6 mm a texel.

### 3.2 Why not inside the galaxy march

The march's modules declare 15 or 16 sampled textures against a portable limit of 16, and four storage outputs, also the limit. It also runs at half size. A planet is therefore one event at a depth.

### 3.3 Composition

    pixel = F + S_near + T * layer_light + through * ( M - F + S_far + T_all * sky )

`M` is the galaxy's light over the whole ray, from the live march or from sky tiles. `F` and `T` are its light and transmission in front of the body, from a few extra rays; near a planet they are 0 and 1. `S_near` and `S_far` are stars nearer and farther than the body. Planets, moons, rings and resolved suns sort inside the layer.

### 3.4 Pass order (new in bold)

1. LOD, clear, cull.
2. **page-bake**; **page-horizon** (with heat), at most 8 pages each.
3. **weather-roll**: columns, star depth per detailed sun, light volume for the rest.
4. **air-view**: one table in the camera's frame, all suns summed.
5. **sea-waves**, when in reach.
6. **body-raster**: plants, stones, sea mesh, ring pieces.
7. **body-trace**: ground where nearer; resolved suns.
8. **surface-light**: each visible pixel once, over all suns, plus glow.
9. **cloud-march**: 1 pixel in 16, with air and rain.
10. **layer-resolve**: history, clouds, haze, rings.
11. **sky-fill** (a slice) and **sky-read**, or the live dust march when outside a system.
12. Star raster; scene tiles.
13. Telescope, exposure, look, display.

### 3.5 The stored sky

**Why.** From inside the galaxy near the Sun the landed frame takes 429 ms, and a newer version in work roughly 99 to 116 ms (section 5). No planet can meet 17 ms on top of that. But inside a star system the galaxy barely moves, so it can be marched once and read many times.

**What it is.** A new form of the existing closure pages (`photoreal/src/photometric/volume/closure.ts`), not a second cache.

- Tiles by **direction** on a cube, at the level the one detail rule asks for. A telescope zoom asks for finer tiles.
- Filled by the same march, from the camera's place. They store the same light, depth and distance steps the march writes, so star raster and scene tiles read them unchanged.
- Stars stay live, at full sharpness, dimmed by the stored depth. Only the smooth light, dust and gas are stored.
- The same tiles, averaged down, give the sky dome: nine numbers per node that light the ground at night.

Today closure pages belong to one camera and end after 8 degrees of turn. Inside a galaxy they also march everything within 0.35 scene units each frame. They are switched off there "until they match a corrected reference". The sky form differs in both points: it is keyed by direction, so turning costs nothing once a tile exists, and it stores the whole ray, because travel is tiny.

**How long a tile lasts.** Until parallax reaches half a stored texel. A stored texel is about 0.7 mrad, two screen pixels. For matter 1 pc away that is about 70 AU of travel (DERIVED); matter 10 pc away allows 700 AU.

**Refill cost** (DERIVED, rough). One view is about 1.4 M half-size rays, and the whole sphere about 18 views. The newer inside version costs at most some 100 ms for a view.

| Case | Work | At 2 ms a frame | At 8 ms a frame |
|---|---|---|---|
| First view on arrival | 1 view | 50 frames | 13 frames |
| Turning into tiles not made yet, 30 degrees a second | about half a view a second | 25 frames of work in 60: keeps up | - |
| Flight inside a system at 1 AU/s | 1 view a minute or more | about 1 frame in 80 | - |
| Whole sphere | 18 views | 15 s | 4 s |
| Band switch | 1 view, old picture held | 0.8 s | 0.2 s |

- With the landed version (429 ms) every line is about four times worse. The stored sky gains from the galaxy lane's work but does not wait for it.
- Fill order: visible, then along the predicted turn, then the rest. On approach, tiles are begun before the planet fills the view.
- **Fast flight between stars** outruns the tiles. There the live march runs and its cost is the galaxy lane's problem. The change-over blends over the travel that uses up a tile, so nothing jumps.
- When day air outshines the sky **in every channel**, steps 11 and 12 are skipped. In radio and thermal bands that is often not so.
- Memory (TARGET): 75 MB for the visible view, a margin and coarse tiles all round. While tiles are in use, the live march's own half-size history (69 MB, by its design notes) is not needed.

### 3.6 Bent rays

`ray_leg(px, leg)` gives origin, direction, width and spread. Trace, light, cloud and sky tiles take any ray. Cone start, air view table and raster work only for plain camera rays. Bent tiles start at the shell, march the air tables and use far plant cells.

### 3.7 Reuse of the last frame

One module. A point moves with its body, cloud or water; old values are clamped to today's neighbours and gone within 6 frames. A band change clears it.

---

## 4. One rule for detail

Ray width `w = w0 + spread x t`. The angle is max(pixel, optics limit x o); `o = 0` is the limitless eye. The wanted texel is `1.5 w`, and `level = log2(2R / (64 x 1.5 w))`.

| Feature over footprint | Shown as |
|---|---|
| over 10 | Own shape |
| 7 to 10 | Dissolves into page bump |
| 2 to 7 | Relief on the page |
| under 2 | Shares, slope spread, darkening |
| Body under 3 pixels | Point with phase curve, summed over suns |

- **Averages.** Shares keep mean light in every band. Lost slope adds to roughness; lost shadow becomes darkening. Temperature averages as **emitted light**, not kelvin: a half-hot pixel is brighter at 4 um than its mean temperature says. Keep the spread of `heat` in the page header.
- **Horizons.** Children and parent are compared at four sun heights.
- **Asking ahead.** Predict camera, turn and zoom at 0.25 to 4 s and run the existing `VtResidency.select`. Requests from shaders only count misses.
- **Late data.** Pages enter by the level blend, never by a timer. A late land map waits until its change is under half a footprint or out of view (one summit moved 605 m between maps, one-world-2).

---

## 5. Budget

**What is known**

| Landed renderer, commit 14c6bce0, M3 laptop, 3024x1890, moving, another program sharing the GPU | Median ms |
|---|---|
| Galaxy face on | 30 |
| Edge on | 52 |
| Three galaxies | 39 |
| Close | 47 |
| Inside, near the Sun | 429 |
| Inside, newer version in work | roughly 99 to 116 |

These are MEASURED by the project's timing lane and quoted, not repeated here.

- The frame without a planet is already far above 17 ms. Other lanes are working on it, and planet steps do not wait for them.
- Object views filling the screen took 14.5 to 15.9 ms on an M3 at full size (MEASURED, `object-speed.md`). About 10 ms of one did not depend on step count, and estimates from counts were about 2x too kind.
- No planet pass has been timed.

**Milliseconds, one sun, eye-like bands, sky tiles in place (all TARGET)**

| Part | Orbit | Valley | In cloud | Forest | Sea |
|---|---|---|---|---|---|
| Bake, horizon, heat | 1.0 | 1.0 | 1.0 | 1.0 | 0.5 |
| Weather, air, waves | 0.6 | 0.6 | 0.6 | 0.6 | 1.0 |
| Raster | - | 0.3 | - | 2.5 | 1.5 |
| Trace | 0.8 | 1.5 | 0.8 | 1.0 | 0.4 |
| Surface light | 1.0 | 1.2 | 1.0 | 1.4 | 1.6 |
| Cloud march | 1.0 | 1.5 | 2.5 | 0.8 | 1.2 |
| Resolve | 1.2 | 1.2 | 1.2 | 1.2 | 1.2 |
| **Planet** | **5.6** | **7.3** | **7.1** | **8.5** | **7.4** |
| Sky tiles, stars, scene | 2.2 | 1.0 | 1.0 | 1.0 | 1.0 |
| Optics, look, display | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 |
| **Frame** | **11.3** | **11.8** | **11.6** | **13.0** | **11.9** |

- A valley at night with many stars belongs nearer the orbit column for the sky.
- Add up to 2 ms while sky tiles fill, and up to 1 ms for a second sun.
- Near leaves as covers are not in the forest column; their cost is unknown.
- Eight nodes instead of four add arithmetic but almost no page reads; the cost is unknown.

**Megabytes (TARGET, from formats)**

| Per pixel | MB | | Maps, one sun | MB |
|---|---|---|---|---|
| Depth, normal, kind, distance | 92 | | Pages, 2700 x 14 B x 68^2 | 175 |
| Layer | 69 | | Page table, land maps | 67 |
| Cloud, two copies | 91 | | Cloud columns | 63 |
| Last layer, small targets | 56 | | Star depth, billows, air | 38 |
| | | | Waves **or** plants | 30 / 120 |
| | | | Sky tiles | 75 |
| **Sum** | **308** | | **Sum** | **448 / 538** |

One sun: up to 846 MB. Two: about 895. Ceiling **925 MB**, enforced by one allocator that shrinks pools. This is heavy for a machine with 8 GB.

**Where time will go:** cloud from inside or below (450 to 800 reads a ray, COUNTED by planet-speed); page baking in a dive; leaves; bytes moved between full-size passes.

**Savings from the start**

- Light each visible sample once.
- Reject suns below a page's horizon; run strips only where the cover list is not empty.
- One star depth for cloud, ground, sea and shafts.
- Air is read from a table, never marched for a plain camera.
- Trees become cells, then shares, by footprint.
- The sky is stored.

---

## 6. Tests

| # | Test | Pass |
|---|---|---|
| 1 | **Stored sky against the full march**, same eye, 16 directions, three band sets; then at the end of a tile's allowed travel | No larger than the difference between two noise seeds of the full march; no tile edge at 30x contrast; by eye while turning for 60 s |
| 2 | **Stored sky in motion:** arrive, turn, zoom, leave the system | No missing tile in view after arrival; no jump at the change-over |
| 3 | Same place from every level | Height within half a texel; light within 2 % in visible, near **and** thermal infrared |
| 4 | Shadow kept between levels | Within 3 % |
| 5 | Globe, disc and point at five phases, one and two suns | Within 3 % |
| 6 | Water, sediment, cloud, rain | Closed to 1 % |
| 7 | Same seed, same bits, any number of workers | Equal hashes |
| 8 | CPU against shader: noise, `ground()`, substances, water, `light_at` | 1e-5; light 0.5 % |
| 9 | A cause with no means | Exactly zero |
| 10 | Neighbouring ground pages | Equal along their shared edge |
| 11 | **Suns add:** a frame with several suns against the sum of single frames | Within packing error (0.4 %) |
| 12 | **Suns swap; twins:** order changed; two equal stars in one place against one of double light | No change; equal light |
| 13 | **Contact:** share through first and last contact | No jump; error at most 0.03 |
| 14 | **Eclipse kinds:** ring, total and transit from real distances | Right kind at the right place |
| 15 | **Leaves:** mean light under a crown as covers, as a mix and as a share by direction | Within 3 %; light spots turn to crescents in an eclipse |
| 16 | **Night side** | No starlight beyond what air bends and scatters |
| 17 | **Band change** | No page written; picture equals a fresh start |
| 18 | **Nodes** against a full spectral sum, visible and one gas band | Within 1 % |
| 19 | **Signatures:** leaf rise past 0.7 um, dark near-infrared water, warm night ground | Right sign and size against a source |
| 20 | **Missing data** always has a note | None silent |
| 21 | **Emission:** closed box at one temperature | Every substance equals Planck |
| 22 | Page lookup equals tree | Exact |
| 23 | Memory tour with two suns | Never over the ceiling |
| 24 | Dive, fast zoom, and halt | 0 misses; no visible change after frame 6 |
| 25 | Bent path against camera path | Within 3 % |

Every finished object also gets a visible, near infrared and thermal sheet, judged by eye.

---

## 7. Build order

Each step lands in the live renderer with a picture and a timed run at 3024x1890.

| # | Step and picture | Feeds it | What must change |
|---|---|---|---|
| **0** | Bands in live: custom wavelengths on the galaxy | `backup/full-spectrum` | Take `spectrum/` and its hooks in `spectra.ts`, not the whole branch; add `scale` |
| **1** | **Lit ball under two suns** | `endless-zoom`; planet-speed `common.wgsl` | Below |
| **2** | **Stored sky:** the ball against the Milky Way from inside, turning, in three bands | `closure.ts`; one-world-2's star ladder as reference | Below |
| 3 | Moon, orbit to ground | planet-speed `solid-*`; planet-surfaces craters | Pages owned by the tree; shares; horizon per sun |
| 4 | Dive film; the moon at night in thermal infrared | planet-speed `solid-seen`; planet-surfaces heat model | Prediction; `Lost`; heat pass |
| 5 | Air: ridge sunset, total eclipse, red moon | planet-air-2, sky-light, many-suns | Point-light table, strips, limb table, order 2 |
| 6 | Earth-like globe | planet-land-2, `gcm.rs` | Rust port; climate from the light list |
| 7 | Ground from its history, in three bands | **ground-history**, terrain-shared | The changes of 2.7; `ground()` as the GPU baker |
| 8 | Clouds, with a moon's shadow crossing | **planet-clouds-4**, planet-speed `cloud-*` | Content and size for opacity; star depth per sun; pages follow the camera; grown clouds and fog as column and brick sources |
| 9 | Sea and shore | **ocean-2**, planet-speed `sea-*` | The changes of 2.8; glitter for every sun |
| 10 | Stones, cliffs, plants, sun through leaves | planet-land-2, living-ground | Ratios for metres; leaf spectra past red; leaf covers and gaps by direction |
| 11 | Rain, wet ground, snow | planet-weather | Rain in the cloud march |
| 12 | Rings and giants | rings-ice, planet-giants, giant-descent | Decks as cloud layers; rings as covers |
| 13 | Lens; native build | live-observer | Bent paths |

**Step 1 in detail**

- *In:* one plain sphere, two suns of different colour, one small moon crossing one of them, a uniform 290 K glow. No pages or air.
- *Shows:* clean edge in motion; no jitter at 10 m; two tinted shadow edges; the moon's soft shadow; a resolved sun with a bite out of it; the same view in thermal infrared; dust dimming it from 100 pc.
- *Changes:* the near limit, now fixed at 1.5e-4 units in `photoreal/src/photometric/renderer.ts`, becomes per frame.
- *Reports:* the time the ball's own passes add, and the time of every existing pass.

**Step 2 in detail**

- *In:* the sky form of closure pages, keyed by direction, with stars live. First a held camera, then turning, then flight inside the system, then leaving it.
- *Shows:* the ball in front of the Milky Way from near the Sun, turning freely, at a frame time set by the planet and not by the march.
- *Settles first:* why closure pages inside a galaxy do not match their reference today. If the stored form cannot pass test 1, nothing after it can meet 60 frames a second at night or from orbit.
- *Reports:* read cost a frame; fill cost a view; memory; travel before a tile expires; time from band switch to new picture; tests 1 and 2.

---

## 8. Most likely to fail

1. **The stored sky does not match, or fills too slowly.** Closure pages inside a galaxy are switched off for a known mismatch, and the refill figures rest on another lane's rough timing. *Plan:* step 2 is small and early, and is measured against the full march before anything depends on it.
2. **Land maps in a fast first dive.** About 400 maps at some 8 s of a core each is near an hour (branch figures, TypeScript). *Plan:* start at the landing place, make one level fewer, pace travel. Settle it at step 6.
3. **Near and far disagree.** Shadow, shares and heat must add up at every level, now in every band. *Plan:* tests 3 and 4 gate each operator.

Clouds from below, times two suns, are the dearest view. If they miss their target, cut near billow octaves first, never resolution.

**Turned down: planets as triangle meshes composed over the galaxy.** Probably the fastest plain ground. But it adds a second hierarchy and one shadow-map system **per sun**, from metres to thousands of kilometres. It also serves only camera rays, while light, mirrors and lenses need any ray.

**Also refused**

- Baked colour pages: about 5.6 s for a band switch, and wrong with two suns.
- One averaged sun: wrong shadows and colours.
- Planets inside the galaxy march: no room.
- Marching the galaxy live behind every planet: 99 ms or more.

---

## 9. Open points

- **Step 0 pulls an old branch forward.** It touches the galaxy's bands, so it needs agreement with whoever owns them.
- **Memory:** about 895 MB with two suns. Dropping the second detailed sun saves 49 MB.
- **All lands change** with one noise and caused materials. Earlier pictures will not come back exactly.
- **No look is confirmed against photographs yet.**
- **Spectral data** beyond 2.2 um is missing (9.1).

### 9.1 Missing data, and what would close each gap

**Nothing here has been downloaded.** The names are from memory. Range, licence and current version must be checked before any is approved. Until then a missing band shows the substance unlit, with a note on screen, and no value is invented.

| Gap | State now | Datasets that would close it |
|---|---|---|
| Rock, soil and mineral reflectance, visible to thermal | Visible, or up to 2.2 um; part typed from memory | USGS Spectral Library Version 7; ECOSTRESS Spectral Library (successor of ASTER's); RELAB (lunar soils, meteorites, planetary analogues) |
| Surface emissivity, thermal infrared | Missing | ECOSTRESS library; ASU Thermal Emission Spectral Library; MODIS UCSB Emissivity Library. As a check on a whole globe: ASTER Global Emissivity Dataset, CAMEL |
| Leaves: reflectance and transmittance | Visible | LOPEX93; ANGERS; PROSPECT-D coefficients (0.4 to 2.5 um); ECOSTRESS vegetation for thermal |
| Leaves in ultraviolet | Missing | None recalled by name; needs a search |
| Liquid water, ultraviolet to radio | 0.40 to 0.70 um, typed from memory | Pope and Fry 1997 (visible); Hale and Querry 1973; Segelstein 1981 |
| Sea water in radio, with salt | Missing | Meissner and Wentz 2004 and 2012; Klein and Swift 1977 |
| Ice and snow, ultraviolet to radio | Visible | Warren and Brandt 2008 ice constants; SNICAR for grain size and dirt |
| Liquid methane | Two rough values | Martonchik and Orton 1994 |
| Gas bands: water, carbon dioxide, methane, ozone, ammonia | No line data found in the branches read | HITRAN2020 with its collision-induced sets; HITEMP and ExoMol for hot gas; MT_CKD water continuum; MPI-Mainz UV/VIS Spectral Atlas |
| Haze, dust and smoke constants | Visible for most | OPAC; the HITRAN aerosol index set; Wolff et al. 2009 for Mars dust; Khare et al. 1984 for tholin |
| Radio reflection and depth of soil | Missing | Hallikainen et al. 1985; Dobson et al. 1985; the Mironov soil model; Lunar Sourcebook tables for dry regolith |
| Ground roughness at radio lengths | Missing | LOLA surface roughness products for the Moon |
| Night heat of the Moon, as a check | A model only | Diviner Lunar Radiometer global temperature maps |
| Airglow lines | One brightness value | UVES night-sky atlas (Hanuschik 2003); Cerro Paranal Advanced Sky Model |
| Aurora and lightning lines | Aurora branch not read; lightning missing | Vallance Jones, *Aurora* (1974); Walker and Christian 2017 for lightning |
| Star spectra and limb darkening | Black bodies in most prototypes | PHOENIX library (Husser et al. 2013); ATLAS9 grids; TSIS-1 Hybrid Solar Reference Spectrum; Claret's limb-darkening tables |
| Stars below 912 A, flares, coronae | Missing, for the galaxy too | MUSCLES Treasury Survey; CHIANTI |
| X-ray from bare ground | Missing | xraylib or the NIST XCOM tables with the ground's elements; Chandrayaan-2 CLASS as a check |
| Gamma rays from ground and air | Missing | Fermi-LAT spectra of the Moon and of Earth's limb |

Suggested order: rock and soil, liquid water, ice, gas bands, leaves. These five cover most of what a thermal or near infrared planet shows.

---

## 10. What this plan rests on

- **Read in full:** the briefs; the documents of planet-speed, one-world, nested-frames, planet-surfaces, terrain-shared, land-kinds, planet-air and living-ground; the ground-history interface document; `planet-water/src/lib.rs`; live `frame-graph.ts`, `residency.ts`, `pool.ts`, `scene-tiles.wgsl`, `packed-light.wgsl`; `frames.ts`.
- **Read in most parts:** the documents of planet-land, planet-weather, rings-ice, planet-clouds and the earlier planet-ocean; `spectrum/DESIGN.md` sections 1 to 13 with `domain.ts`, `band.ts` and `passband.ts`; ground-history's `state.ts`, `page.ts`, `conditions.ts` and `ground.ts`; `march.rs` and `air.rs`; `dark-matter.ts`.
- **Skimmed:** the object-speed, planet-giants, landforms and dark-matter documents; the rest of `ocean-2`; live march, closure and camera code; planet-speed's host and solid shaders.
- **Only the commit list:** `planet-clouds-4`, `sky-light`.
- **Not opened:** any picture; planet-speed's cloud, sea and lava shaders in detail; `planet-elements`, `planet-lava`, `planet-aurora`, `planet-discs`; the papers and datasets named above.
- **Not verified:** branch test results, counts and the timings in section 5 are quoted from their sources.
