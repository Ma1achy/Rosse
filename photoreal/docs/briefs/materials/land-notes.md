# Natural ground and water: notes to land.jsonl

200 entries: 143 made, 19 shown, 4 named, 34 missing. Quality of the made ones: 3 for 6, 2 for 66, 1 for 62, 0 for 9 (five are bad; quartzite, dolerite and sky-island rock were not judged for lack of a close picture; the cloud deck is listed only to say it is no surface).
Quality was judged from crops at true pixel size (`sheets-land/full-01.jpg` to `full-37.jpg`), except `studio-worlds`, which exists only as small round sheets. Overviews of all folders: `sheets-land/<folder>-N.jpg`.
All pictures are offline drawings, none is from the engine. Paths below: pictures under `cloud-images/`, code under `photoreal/tools/objects/` on `cloud/<branch>`.

## Before anything is built

1. **The base branch lacks the mended rock.** `cloud/one-light` (the base named in jobs/materials.md) has neither `rock-look/` nor `ground-close/`, and its `land-kinds/matter.ts` and `ground-history/ground.ts` are the versions from before the mending (blob 006a9abbc against eeb402a52 on rock-look). Starting there brings the vertical streaks back. Take `rock-look`, `land-kinds`, `ground-history` from `cloud/rock-look` and `ground-close` from `cloud/ground-close`.
2. **The engine has six ground substances**: basalt, sandstone, dust, stained soil, dark sand, shale (`foundation-almagest: photoreal/src/photometric/body/land/spectra.ts`). Its page format holds shares of five substances a page, loose cover in four sizes, wetness, and a free channel for grass and snow (`body/land/page.ts`). It has no roughness, coat or light-through channel; the older planet page in `planet/solid.ts` keeps one colour and a roughness. 200 kinds do not fit without a change there.
3. **All reflectances are typed from memory** (marked PRIOR in every table). There are at least nine tables, and the same substance differs between them: Mars dust at 0.55 um is 0.155 in planet-surfaces, 0.170 in ground-close and 0.132 in the engine.

## The ten worst surfaces

| # | Picture | What is seen | Cause in the code |
|---|---|---|---|
| 1 | `landforms-dry-images/cliffs-canyon.png`, `joined-desert-ground.png` | Barcode stripes down the whole wall, foot like poured resin | `landforms-dry: landforms/scarps.ts:72`: varnish is noise with 3 m across and 60 to 90 m up, 42 % dark; the wall itself is a height map (`landforms/scene.ts` `h()`), so it has no relief of its own |
| 2 | `landforms-fire-images/full/spine-air.png` | A brown curtain | Same fault: `landforms-fire/scene.ts:105` divides height by about 14 (`dn * 0.07`) before asking the noise; hand-typed colours at `scene.ts:20` |
| 3 | `landforms-water-images/calving-low.png` | Ice front of candle stumps | `landforms-water/water/icefront.ts`: towers are heights on a grid, one value a place, so faces are drawn out between two cells; no layers, cracks or blue by depth |
| 4 | `landforms-dry-images/ice-chaos-low.png` | A white bed sheet as an ice cliff | `landforms/ice.ts:31` paints `oldIce` 1 everywhere; the face gets one colour and no detail asked in space |
| 5 | `ocean-2-images/rocks.png` | Melted chocolate spires, oil-black pebbles | `planet-ocean/src/shore.rs:30`: blocks as heights raised by a power and 1 m noise, so steep parts stretch; wet half gets full gloss with no grain (`render.rs:116` `land`) |
| 6 | `ocean-2-images/lava.png` | Orange paint on dark water | `planet-water/src/lib.rs:50` gives lava one temperature (1420 K); `render.rs:109` uses the sea-foam lace as crust. `planet-lava/thermal.ts` already has the cooling law and is not used |
| 7 | `ground-history-images/c-rot-low.png`, `c-limestone-low.png` | Grass like ribbed wool | `ground-history/ground.ts:115`: cells are pushed along x only by a fast warp, which shears them into ribs. A stand-in that stayed in every picture |
| 8 | `land-kinds-images/full/m-gravel-low.png`, `m-red-soil-low.png` | Stones like haystacks with streaked sides | `land-kinds/lib.ts:77` `pack()` and `matter.ts:81` `rubble()` put stones into the height map: no underside, no contact, sides one cell wide |
| 9 | `wild-worlds-images/worlds/dyad-wide.png`, `mere-eye.png` | Alien ground as watercolour cushions | `wild-worlds/draw/wild.rs:90` `earth()` (material kind 9) gives two tones of noise and a bump; roughness 0.95 and one tint for all worlds (`wild-worlds/land.ts:16`). No stones, grains, cracks, wetness |
| 10 | `land-kinds-images/full/w-enceladus-stripes.png`, `w-io-sulphur.png`, `w-pluto-cells.png` | Whitest ground drawn grey, streaked sulphur walls with orange wires, cardboard mountains | `land-kinds/lands/worlds.ts:53`: each world is its own scene with its own shapes and colours, not the shared state; ice never gets light through |

Close behind: waterfalls as hanging sheets (`rivers-lakes-images/cascade-bank.png`), saw-tooth crack edges (`faults-and-fire-images/pics/mud.png`), pancake ice (`ocean-2-images/pancakes.png`), the striped scree apron in `crags-images/final/valley-3024.png`, white winter wood (`living-places-images/views/winter.png`).

**Five causes explain nearly all of it:**
- Steep things held in height maps (1 to 5, 8, 10). Patterns asked by plan position or with the height divided.
- One noise at every size, so nothing shows its scale. Real ground has parts: grains, crumbs, plates, chips, each with its own shade.
- Light through is almost never used: ice, snow, salt, quartz, marble, opal all read as white plaster. Fields for it exist (`soft`, `day`, `deep`) but only the ice cave shows it.
- One roughness a kind. Varnish, glacier polish, wet edges, lava glass and mica do not change it enough to see.
- Edges all worn by the same radius: fresh scree, river stones and chalk share one soft outline.

## Five ways that should become the shared one

| What | File and function | Why |
|---|---|---|
| Colour from what it is made of | `rock-look: land-kinds/light.ts` `blend()`, `coat()`, `wetter()`; mineral optics of `planet-elements: planet-elements/minerals.ts` and `skin.ts` for the airless bands | Mixtures by share, thin coats, wet film. The second has formulas, density, hardness and 0.35 to 2.5 um and should feed the first |
| Look from history | `ground-history/laws.ts` and `operators.ts:101` `OPS` (cool, rot, run, frost, heat, wind, hits and more) writing one state row, `ground.ts` `ground()` drawing it without knowing names | Exactly the owner's rule, and already partly in the engine (`body/land/history/`) |
| Rock as bodies, one reflection law | `rock-look/blocks.ts` `blocks()`, `columns.ts`, `sides.ts` `sides()`, `law.ts` `reflect()`; record `Out` in `land-kinds/tiles.ts:7` (colour, alpha, f0, wet, soft, open, lost, metal, day) | Removes stretched walls; the law keeps energy within 3 %; a WGSL form exists (`gpu/light.wgsl`) |
| Loose pieces that lie at rest | `ground-close/src/place.rs:46` `drop()` with size classes, `stone.rs:10` `Solid::new`, `paint.rs:18` `rock()`; for angular scree `photo-real/src/stone.rs:5` `stone()` | The shingle and the valley scree are the best ground we have. One record of numbers a kind (`kinds.rs`, 34 kinds) |
| One liquid for all worlds | `ocean-2: planet-water/src/lib.rs` `Record`, `foam.rs:50` `cover()` | Sea, lake, river, flour, peat and methane are values of one record over 31 bands; foam keeps its mean at any distance. Needs more base liquids and `planet-lava/thermal.ts:13` `cool()` for melts |

Also worth lifting: `rock-world/draw/src/stone.rs` (growth plates, healed breaks, veins on one body), `rings-ice-2: ringed-giants/swarm/shape.rs` (broken, chipped, worn, frosted in that order) and `light.rs:75` (skin of fine grains), `planet-lava/crust.ts:23` (heat fixed to each plate).

## Separate material systems found: 21

| Branch and file | Takes | Gives |
|---|---|---|
| planet-surfaces: `planet-surfaces/materials.ts` | name, wavelength | 23 spectra, Hapke or rough matte; roughness as slope |
| land-kinds, rock-look: `land-kinds/matter.ts`, `light.ts` | `Rock` record (13 kinds), place, footprint | `Out`; 45 mineral spectra. Two versions exist, see above |
| ground-history: `ground.ts`, `stone.ts` | state row from causes, `Stone` (10 kinds: stuff, strength, solubility) | `Out` |
| rock-look: `law.ts`, `skins.ts`, `gpu/light.wgsl` | `Out`, piece that was hit | light; coated matte plus gloss |
| ground-close: `src/kinds.rs`, `paint.rs`, `soil.rs` | `Kind` (34), `Weather` (9 numbers), `Ask` | colour, alpha, f0, depth of light, flakes, grain; 3 bands |
| photo-real: `src/tint.rs`, `rock.rs`, `stone.rs` | what a spot went through (`Lived`) | carbonate colour only, linear RGB by hand |
| crags: `src/crag.rs` | one of 5 hand-typed tone sets, snow, sun, water run | colour and roughness |
| landforms-dry, terrain-shared, planet-land-2: `landforms/scene.ts` `Look`, `terrain/face.ts`, `floor.ts` | shares of named spectra | mean colour, slope roughness |
| landforms-fire: `landforms-fire/scene.ts:20`, `views.ts:75` to `104` | `MAT` id | RGB typed by hand, one palette for each world |
| landforms-water: `landforms-water/view.ts:25` `earthLook` | cover name | two colours, patch size, bump, gloss |
| faults-and-fire: `src/matter.rs`, `draw.rs:53` `skin` | cell of cause fields, 37 spectra | colour at 3 nodes, gloss, heat |
| planet-geology: `src/rock.rs`, `optics.rs` | 14 rock kinds, rust, 8 wavelengths to 10.6 um | colour and own heat |
| planet-elements: `minerals.ts`, `skin.ts`, `optics.ts` | mass shares of 45 minerals, grain size, exposure age | reflectance in any band, elements. From orbit only |
| planet-lava: `thermal.ts`, `crust.ts`, `scene-land.ts` | time since a skin was exposed | temperature, crust depth, Planck light |
| ocean-2: `planet-water`, `planet-ocean/src/render.rs`, `ice.rs`, `under.rs` | liquid record, waves | water, foam, floes; sand and rock by hand |
| rivers-lakes: `planet-rivers/src/scenes2.rs`, `waters.rs`, `draw.rs` | six more water records; stones of ground-close | water, falls |
| underwater: `planet-ocean/src/dive/matter.rs` | 19 spectra by wavelength, place on the floor | colour, wet shine |
| rings: `ringed-giants/ringmodel.py`, `swarm/shape.rs`, `swarm/light.rs` | depth and albedo by radius; ice piece record | sheet or pieces, own heat |
| living-ground tracer (`draw/src/main.rs`, `more.rs:87`), used by living-places, alien-lands, wild-worlds, studio-worlds, rock islands | `Mat` (kind number, two colours, roughness, f0, bump, moss, spot, lichen) | plants first; ground is kind 9, two tones |
| rock-world: `draw/src/trace.rs:14`, `land.rs:39` | `Mat` enum | colour, roughness, f0, temperature |
| space-builders: `src/mats.rs`; spacecraft: `src/mats.rs` | named `Mat`, 8 knots to 10.6 um | built things plus moon soil, rock, water, sand, ice |

The engine is one more: `body/land/spectra.ts` (6 substances) beside `body/land/history/minerals.ts` (a copy of the land-kinds minerals), so it already carries two.

## Missing, most useful first

1. Asteroid, comet and metal ground to stand on. Orbit colours exist, the ground does not.
2. Puddles, rings, droplets, drying edges: rain falls on ground that does not answer.
3. Trodden earth, ruts, ploughed soil, engine-scoured ground: every settlement and landing needs them.
4. Icicles, clear black ice, melt layers, rime needles, slush.
5. Glacier-scratched rock, cave stone, fossil beds, coloured sands, desert living crust, wrack line, guano.
6. Glass ground and beads, tar pools with film colours, native copper, opal (needs a colour-by-angle term), banded iron.
7. Frozen air, hydrogen and nitrogen liquids, ammonia slush, dense deep ice.
8. Two loose covers in layers (ash on snow, snow on scree): the state row holds one cover.

`cloud/world-atlas` names a ground for each of its worlds in `worlds/records/*.json`, field `ground`. The missing rows cite the ones that need something new. Most of the rest are the known kinds in another colour.

## Not reached

- `sky-islands`, `living-coast`, `exact-ground`: code only skimmed, no picture folders here.
- `planetary-images` and `variety*` hold nebulae: no surfaces in them.
- `one-world` and `whole-weather`: overview and a few crops. Stars and rings: only a few crops each.
- Folders alien-seas, reef-life and plant-kinds belong to the other two parts, and so do living mats of plants on ground.
- Clips were not watched, so flicker and swimming of patterns are not judged.
- Roughness, sizes and albedos in `land.jsonl` come from the code where it has them; for missing kinds they are from general knowledge and need a source.
