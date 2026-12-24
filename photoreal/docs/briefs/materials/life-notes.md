# Living things: notes to life.jsonl

187 lines. Quality is by eye from the picture at its own pixel size (crop from the middle or the telling part). Pictures: `<branch>-images/`. Code paths below are under `photoreal/tools/objects/` on `cloud/<branch>`. Contact sheets: `sheets-life/`.

**Read this first.** The best described coats have no pushed picture: `animals-2`, `birds-2`, `reptiles`, `small-animals`, `small-green`, `inner-zoom` and `sky-islands` have no images branch. They carry quality 0 = unseen, not bad. What the pictures show of fur, feathers and turtles is the older code (`earth-animals`, `birds`). Drawing one close picture of each is the cheapest next step.

## The ten worst surfaces

| Picture | What is wrong | Cause in the code |
|---|---|---|
| `reef-life-images/vent-colony.png` | bacterial mat with stair-step edges | `reef-life` `reef-life/deep.ts:10`: the `mat:` rule picks one of two materials for each mesh cell by a threshold; nothing blends |
| `reef-life-images/bleached.png` | cyan plastic lumps | `reef-life/coral.ts` with `stuff.ts`: pigment goes to 0 on one pale base, and cups of 1.3 mm fall under a pixel with nothing in their place |
| `alien-beasts-images/rollers-face.png` | ink lines of a cell net on a smooth head | `alien-beasts` `living-ground/draw/src/beast.rs:15-23` (`crowd`, `relief`): dark seams and tone do the work, height is slight and there is no overlap or shadow |
| `alien-beasts-images/hider-face.png` | green lump under cloth-like grain | the same `relief`, one tone; the grain is left by the noise filter of the drawing |
| `alien-beasts-images/drifters-body.png` | veins are black loops that join nowhere | `beast.rs:38` `vessels`: the borders of two cell nets are used as vessels; they are not a tree fed from a root |
| `aliens-2-images/rounds/r2-first-coats.png` (pale walker) | hard turquoise camouflage where light should come from inside | `aliens-2` `life-core/cover.ts:41-45`: light is a share laid on skin points, and whole triangles go to a second glowing material. Round 4 is softer, still paint |
| `birds-images/portraits/kingfisher.png`, `flamingo.png` | fish-scale plates; flamingo like leather | `birds` `birds/src/plumage.rs:38` and `draw.rs:39`: flat vanes pressed on a smooth body, one colour choice for a feather, barbs only as a tone |
| `earth-animals-images/not-good-enough/turtle.png` | cartoon net, smeared rays | `earth-animals` `animals/src/more.rs:18-30`: scales are colours at mesh corners from a 3-D cell net; only the shell seams have depth |
| `living-ground-images/close/bark-maple.png`, `bark-palm.png`, `bark-joshua.png` | torn black shards in low sun; curtains of stretched noise | `living-places` `living-ground/grow.ts:129` moves the trunk by the tile's height while `draw/src/main.rs:33` bends the normal by the same tile. Likely cause of the shards: shadows fall on coarse triangles that the smooth normal does not know (read from code, not tested) |
| `living-ground-images/close/leaf-cherry.png`, `leaf-birch.png` | flowers and leaves are folded card with straight edges | `living-ground/leaf.ts` `leaf`, `bloom`: too few points for a near view; the level does not follow size on screen |

Close behind: generated plants and one-coat bodies (`creature-generator-images/finals/*`), eggs like clay (`alien-beasts-images/nest-place.png`), the even glow of drifters (`reef-life-images/drifters.png`, `deep.ts:18`: a fixed emission on a sheet, not by thickness), lichen as yellow paint (`fungi-images/rounds/shelf-4.png`).

Common to nearly all: one roughness for a whole body, colour laid on a smooth form, one size of detail, and nothing taking its place once it is under a pixel.

## Five to make the shared way

1. **Flesh with light wandering inside, pigments as layers on top.** `fungi` `fungi/src/mesh.rs:18` `Mat`, `fungi/src/trace.rs:25` `wander`, `fungi/src/body.rs:63` `white`. Proven by pictures (three of the eight threes). For the engine: a cheap spread by the same scatter and loss numbers.
2. **Substances by true numbers.** `other-life` `other-life/draw/src/stuff.rs:20` `Stuff` (dull, clear, metal with oxide film, cloud, thin film), laws by wavelength in `other-life/matter.ts`. Proven (three threes). Already reused by `studio-life`.
3. **Spectrum = base x pigments, plus glowing proteins and light creep.** `reef-life` `reef-life/stuff.ts:17` `PIG`, `reflectance`; for leaves `living-places` `living-ground/light.ts:11` `slab`; for feathers `birds-2` `feathers/src/pigment.rs:80` `look`. These are one idea in three band sets; make it one table. Proven by brain coral.
4. **A covering made of things, each with place, direction, size, edge and wear.** Scales: `reptiles` `reptiles/src/scales.rs` `Coat::at_pulled` (skin opens between scales when stretched), `cover.rs` `dress`, `shade.rs:13` `skin`. Hair: `animals-2` `animals-2/src/coat.rs:35` `grow`, `animals-2/light/hair.rs:20`. Feathers: `birds-2` `feathers/src/vane.rs:49` `grow`. Best by its code; **unseen**, so judge a picture before building on it.
5. **Age and place decide what grows on a surface.** `small-green` `small-green/src/law.rs` `Kind::fit`, `Kind::radius`, `Patch::new`; look in `coat.rs:19` `lay`. A closed form in seed and time, with a mean for far views: the pattern for all causes (moss, rust, dust, crust). **Unseen** also.

Also worth keeping: the stone maker of `rock-world` (`draw/src/stone.rs:68` `skin_at`: seam, vein, growth layer, fresh break from one form) and the shell films of `small-animals` (`src/look.rs:10` `Film`, twisted stack).

## Separate material systems found

| Branch: file | Takes | Gives |
|---|---|---|
| `living-places`: `living-ground/kit.ts:37` `Material`, `draw/src/main.rs` `dress` | kind 0 to 5, RGB back and through, rough, f0, vein, tile, bump, moss, spot, lichen; rain, dew, frost, snow | normal, colour, through, rough, f0. RGB only; its `main.rs` exists in 20 different versions over the branches |
| `living-places`: `living-ground/bark.ts` | 9 kinds, tile size, depth, 3 colours | 1024 tile: colour and height |
| `living-places`: `living-ground/light.ts` | leaf pigments in ug/cm2, star temperature | RGB back and through |
| `alien-beasts`: `draw/src/beast.rs` | body noise shares (scaly, plate, crease, wet, thin, worn, fold) | kinds 9 to 12: skin, eye, hair, web |
| `aliens-2`: `life-core/cover.ts`, `draw/src/cover.rs` | region record: 2 pigments (RGB), pebble, crease, fold, horn, gloss, wet, mud, scales, fur, glow | kind 13; used by `aliens-vesper`, `other-peoples` |
| `earth-animals`: `animals/src/coat.rs`, `out.rs` | 2 pigments by wavelength | hairs and painted skin, kinds 4 to 11 |
| `animals-2`: `coats/*.coat`, `src/coat.rs`, `light/hair.rs` | 24 numbers painted by bone and path; wet, mud, dust, wind | hairs with five-part light |
| `birds`: `birds/src/pigment.rs`, `draw.rs` | 5 pigments, film | feather, horn, skin, leg, web, eye; heat view |
| `birds-2`: `feathers/`, `birds-2/src/coat.rs`, `trace.rs` | dose of 4 pigments, blue sponge, film, wet | barbs as strips, light through |
| `reptiles`: `shade.rs`, `scales.rs`, `geo.rs` `Stuff` | 8 amounts (3 pigments, crystal share and peak, soft, rough, thin) | any wavelength, film, light spread |
| `small-animals`: `src/look.rs` `Skin`, `Pat`, `wing.rs` | 4 bands with ultraviolet, film, light spread, 10 patterns | full layered surface, hair |
| `fungi`: `mesh.rs` `Mat`, `body.rs`, `earth.rs`; reused by `small-green` | 5 bands, scatter and loss per mm, 3 pigments, glow | flesh, sheet, solid, water |
| `small-green`: `coat.rs` `Pal`, `law.rs` | conditions, age | who holds each spot, height, pigments |
| `reef-life`: `stuff.ts` | 16 bands: base, 2 pigments, proteins, glow, creep | surface under water |
| `alien-seas-2`: `src/dive/matter.rs`, `src/alien/life.rs` `Hide`, `src/dive/life.rs` | 19 spectra; 2 tissues, marks | colour, through, shine, by the view's bands |
| `other-life`: `matter.ts`, `draw/src/stuff.rs` | laws by wavelength, index, metal n and k | 5 skins; reused by `studio-life` |
| `cloud-life`: `draw/src/stuff.rs`, `maker.ts` `Skin` | 8 bands, inks, ribs, veins, folds, crust, scars, film | back, through, clear, glow |
| `rock-world`: `draw/src/stone.rs`, `trace.rs` | 5 stones, plan of plates | colour, rough, f0, warmth |
| `star-life`: `trace.py`, `shell.py`, `hunter.py` | R0, index, cloud, reflectance, form record | cells at 10 um |
| `creature-generator`: `src/pic.rs` `Hide` | kind, size, depth | one relief, dull light |
| `studio-peoples`: `make.ts` `Stuff`, `common.json` | RGB, rough, spot | living-ground kinds |
| `sky-islands`: `src/grow.rs` `Mats` | material numbers | roots, leaves, moss; not studied further |
| `inner-zoom`: `scope.py`, `dense.py` | thickness, pigment, electron density | microscope looks |

So 23 systems, with band sets of 3, 4, 5, 8 and 16 or free wavelength, and three units of length (m, mm, um). Wet, dust and mud are written at least seven times.

## Missing most

- **Dinosaurs:** one exists (`reptiles` `more.rs:92`, long-neck, tile pebbles, unseen). Lacking: fine hunter scales with lips, rosette scales, horn over bone with vessels, studs, filaments, flying-reptile web, enamel teeth, eggs. `scales.rs`, `crocodile()` and `birds-2` pigments are the starts.
- **Dinosaur-like life:** radiator plates that glow by their own warmth, thin skin over air sacs, worn and dressed scales of a thinking people. Asked for in `docs/briefs/jobs/dinosaurs.md`; no maker yet.
- **For all animals:** a wet or slime layer over any skin, human skin, wool, bone, enamel and gum, velvet antler, vessels under skin, mother of pearl, remains of the dead, guano.
- **Plants:** true end grain and rot, scale trees and cycads, resin, fruit flesh.

## Limits

Studied by crops, not every picture at full size. Causes come from reading code; nothing was run. Sizes marked in millimetres are from records where they exist, else from known nature. `field-guide`, `studio-peoples` and `underwater` had few living surfaces; `endless-zoom-images` holds no cells. `sky-islands` and `living-coast` code was only skimmed.
