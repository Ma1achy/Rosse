# Made things: notes to built.jsonl

267 entries: 146 made, 31 shown, 15 named, 75 missing. Quality of the 192 that exist: 1 passes close by (3), 51 pass from afar (2), 87 clay-like (1), 53 unseen (0).

How to read it. `cloud/<branch>:file:line` is code; a bare path is in `cloud-images/`, and `materials/...` is in this folder's parent. `made`: the code has a pattern or pieces of its own for it. `shown`: seen, but only a colour or noise. `named`: a row of numbers in code, never seen in a picture. `missing` entries carry `states` with new, old and ruined. Quality is by eye from small pictures: spacecraft are 640 x 360, stations 960 x 540, streets 700 px a view, so nothing in space could earn a 3. Instruments, the nods and the little system have no pictures here; all theirs are 0. Two groups of findings below were tested by drawing (on the processor, own copy in scratch); the rest is read from code and picture.

## The ten worst surfaces, with cause

1. **Soft clouds on street walls.** `architecture-images/rounds/round-1-streets-a.png` (3 of 6 streets), `-b.png`. Tested, `sheets-built/blotch-proof.png`. It is mostly the material, not the light: two seeds of the light agree 0.90 to 0.99 on the clouds, and 200 samples without filter show the same ones.
   - First cause: `cloud/architecture:photoreal/tools/objects/buildings/age.ts:9-12`, `wearOf`. Plain noise of about 2.4 m and 0.6 m (`a`, `b`) scales brightness, damp and soot everywhere, whatever the wall is and whether anything could have stained it.
   - Second cause: `living-ground/draw/src/built.rs` case 2, one relief and one flake pattern for mud, lime wash and plaster alike, in noise of 0.35 m; no hand, no layer, no crack.
   - Without both, the unevenness falls from 8.9 to 3.2 % on the open wall and from 12.3 to 6.1 % on the shaded one. Part of what is left in shade is the grain filter (`calm.rs`): at 4 samples the clouds in shade change more.
   - Mend: stain only from causes (drips, foot, lee, soot source) and give each coat its own way of being put on and coming off.
2. **Pale islands on brick.** `buildings-images/rounds/round-2-places.png` (warehouse), `settlements-images/rounds/07-real-buildings.png`. Tested, `sheets-built/brick-proof.png`. Not paint: the one mortar sheet behind the bricks swells by 4 mm and is set back by 2 to 4 mm, so it comes out in front; then it grows its own lichen. `swell: 0.004` in `buildings/solid.ts`: line 84 on cloud/buildings, line 82 on cloud/settlements. Already mended on cloud/architecture (`Math.min(0.004, ...)`). **The other two branches still have it.**
3. **The wheel's rim, a tyre.** `space-stations-images/rounds/00-wheel-low.png`. `cloud/space-stations:.../space-builders/src/wheel.rs:47-49`. Four causes together: blocks of slag, sinter and fused rock whose reflectance is all .08 to .12 and roughness .6 to .7, so 137 000 blocks are one dark matte; a round tube; 110 hoops at even 51 m, which draw a tread; gaps of 0.14 m far below a pixel, which break into black and white dots because they are shape and the fade in `skin.rs:6` (`line`) works only on patterns. The slag also has a 9 m panel pattern laid on 3 m blocks. Mend: glassy and dull sides, blocks from different furnaces and years by region, uneven hoops, a leading side with impacts, and a mean for small gaps.
4. **Ship hulls like chequered paper.** `spacecraft-images/rounds/06-long-home.png`, `05-beyond-2.png`, `space-builders-images/rounds/05-city.png`. `skin.rs` `Pat::Panel`: each plate takes a random grey (up to 22 %) by its number, seams at even steps, the same at 1.2 m and at 900 m (`SAILCELL`). `Pat::Scales` does the same with 40 %. Plates should differ by date, batch and place.
5. **Walls, ground and posts of the walkers all sandpaper.** `other-peoples-images/umbrel-door.png`, `toll-door.png`. `cloud/other-peoples:.../living-ground/draw/src/main.rs:28`: every stone, clay, shell and soil is kind 2, one noise at 0.9 m and one at 6 cm times 45 %. This is why plaster, stone and mud look alike. It is also a separate, older copy of the drawing code.
6. **Reef walls as smears.** `other-peoples-images/weft-door.png`. Same line 28, `shell` in `dress.ts:38`; relief of 6 mm on sheets 15 m high, no growth lines, the rim is a plain brown band.
7. **Glowing coolers as orange paper.** `spacecraft-images/rounds/05-torch-out.png`. `GLOWRAD` has one temperature, 1500 K, for the whole panel (`cloud/spacecraft:.../spacecraft/src/mats.rs:92`). The colour law is right, the heat is not: it must fall from root to tip. White seams come from bare metal edges.
8. **Glass towers.** `buildings-images/rounds/round-2-places.png` (left middle). Panes 1 cm out of line by chance (`great.ts:45`), mirrors of rough .05: beyond 100 m each pane is a pixel or less and flashes white. Needs roughness that grows with what falls under a pixel.
9. **Steel ships as toys.** `buildings-images/rounds/round-1-boats.png`. `painted()` in `matter.ts` gives one colour; pattern 5 in `built.rs` starts rust from noise, not at welds, scuppers and anchor. No plates.
10. **Foils and trusses as black and white dots.** `spacecraft-images/rounds/04-moon.png`, wheel mirrors. `Pat::Foil` tilts facets by up to 30 degrees at roughness .10 with few samples; far off only roughness + .3. Needs the spread of the facets as roughness, by distance.

Also weak: thatch edges (flat brown board), stones on the bridge that shear into splinters because courses follow the curve, slates with bare battens in long stripes, oak beams without grain or shadow, fields without rows, the pyramid without scale.

General: **roughness is almost never touched.** In `built.rs` only rust, lichen and moss change it; every stone, brick, plaster and mortar is .92. Metals in the buildings are half colour and half mirror at once, and borrow the cloth pattern (`vein: 7`).

## The five best, to become the shared way

1. **Pieces truly laid, from a record.** `cloud/architecture:.../buildings/matter.ts` (`Matter`, `Lay`: course, length, joint, bevel, bond, tone by bed or kiln, weight, strength, years) with `solid.ts` `Hands.lay`, `piece`, `ring`, and a fall-back to a mean sheet by pixel size. The cottage wall is the proof.
2. **One reflectance table by wavelength for all bands.** `cloud/space-stations:.../space-builders/src/mats.rs`: eight wavelengths from 0.35 to 10.6 um, last one is 1 less emissivity; `Band::rho` and `Band::body` give eye, near infrared and heat from one row. Values are from memory (its own note says PRIOR) and must be checked.
3. **What happened, by place in the thing's own frame, changing colour, roughness and metal together.** `cloud/spacecraft:.../spacecraft/src/mats.rs:7` `Wear` and the end of `skin.rs` (soot by height over the engine, frost band, char on the windward side, heat tint). `03-landed.png` shows it working. Its `age` is weak: the same for land and vacuum.
4. **Edges and hollows from the real shape, and a fate for each stuff.** `cloud/alien-technology:.../alien-technology/parts.ts:20` (wear from the bend of the surface, `edge` and `grime`) and `stuff.ts` `aged` (rot, rust, copper, glass, chalk by years). Two mends: it changes colour only, and swaps the whole material at a set year.
5. **Shape and skin from the same cut.** `cloud/rock-world:.../rock-world/draw/src/stone.rs:68` `skin_at` (seams, veins, layers, fresh breaks from the same cuts that make the form), beside `cloud/rock-look:.../land-kinds/matter.ts` `Rock` (minerals by share, crystals, beds, joints). `rock-world-images/05-builders.png` is the best built surface we have.

Keep also: `line()` in `space-builders/src/skin.rs:6`, which holds the mean when a line is finer than the pixel, and `seen()` in `built.rs`, which fades by size on screen but forgets to hand the lost relief to the roughness.

## Separate material systems found (16)

| Branch | File | Takes | Gives |
|---|---|---|---|
| buildings, settlements, architecture and the peoples branches | `living-ground/kit.ts:37`, `draw/src/main.rs` `dress` | kind 0-8, RGB, one roughness, f0, bump, moss, spot | RGB, normal, roughness; four different copies (buildings; settlements; architecture; the three peoples branches) |
| architecture, buildings, settlements | `buildings/matter.ts`, `draw/src/built.rs` | 78 rows on architecture; pattern number 0-7 | laid pieces, vertex colour, RGB, normal |
| settlements | `settlements/mass.ts` `mats`, `stage.ts` `TONE` | four grey surfaces; 17 land covers in RGB | vertex colour only |
| other-peoples | `other-peoples/dress.ts` `palette` | 23 names, stone and clay by world | kinds 0, 2, 4, 6 |
| other-peoples, alien-technology | `life-core/cover.ts` | coats of bodies: fur, scale, wet | skin and hairs |
| alien-technology | `alien-technology/stuff.ts` | about 70 stuffs, baked periodic skins of 192 px, density, fate | colour and height, wear at edges |
| studio-peoples | `studio-peoples/common.json` and each record | 35 shared names, more in records | one colour each |
| space-builders | `space-builders/src/mats.rs`, `skin.rs` | spectrum of 8, f0, pattern, size, wear | reflectance by band, normal, roughness, glow, light through |
| space-stations | the same, changed | 68 rows, adds `Veil` | same |
| spacecraft (nods uses its copy) | `spacecraft/src/mats.rs`, `skin.rs` | 81 rows, adds tiles, weld, ribs, tubes, wound, scales, veins, `Wear` | same plus soot, frost, char |
| instruments | the same, changed | 65 rows, adds mesh, grain, drift | same |
| little-system | `draw/src/stuff.rs` | 39 paints added behind the shared list | same |
| nods | `draw/src/small.rs`, `well.rs` `stuff()` | overwrites table slots per scene | names no longer say what they are |
| rock-world | `draw/src/stone.rs`, `trace.rs` | plan of cuts; sound values too | seam, vein, layer, fresh |
| rock-look, ground-history, animals-2 and others | `land-kinds/matter.ts` | minerals, grain, beds, cracks | height, colour, gloss |
| sea-islands and sea branches; engine | `planet-ocean/src/dive/matter.rs`; `src/photometric/body/land/spectra.ts`, `planet/solid.ts` | substance spectra | engine page: height, square root of reflectance, roughness in 8 bits |

The same names mean different things: SLAG is brick (stations) and cast stone (spacecraft); BRASS has three spectra; copper, rust, thatch, brick and glass exist in four to six tables. The engine page has no metal, coat, light through or glow. I found nothing in the engine (foundation-next) that draws a made thing.

## Missing, in short

75 entries. Most needed first: chipped paint in layers, copper from new to green, corrugated iron, spalled concrete, rotten wood, charred wood, broken glass, pits and yellowing on old hulls, dusty and used suits, torn blankets, ice on tanks, leather, plastic, rubber, porcelain, and for others woven stone, living wall, self-healing metal, resin with depth, glass foam. No law of light yet for cloth sheen, gleam along fibres or brushing, films by thickness, or light under the skin of made things (wax, horn, shell, porcelain). The interface draws flat pixels; a camera body of brass, black paint and leather does not exist.

## Not reached

Clips were not looked at; space-builders rounds 0 to 4 only in part; faults-and-fire, field-guide and ocean-world show no built surface worth an entry; other-peoples round pictures 1 to 3 only on a contact sheet. Branches move while this is written; line numbers are of 24 December 2026, about 17:30. Contact sheets: `sheets-built/`.
