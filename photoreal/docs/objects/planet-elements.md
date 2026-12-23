# Planet elements: what the ground is made of

23 Dec 2026. Reference code: `photoreal/tools/objects/planet-elements/`, with hooks in `planet-surfaces/`. Pictures: branch `cloud/planet-elements-images`. Sources and labels: `surface-composition-review.md`.

**In one sentence.** Every place holds shares of a few rocks, every rock is a list of minerals, and colour, element maps, gamma rays, X-rays, heat bands and radar are all computed from that one list.

## 1. Design

```
bulk chemistry ─ melting, floating ─> rocks (components) ─┬─> minerals ─> elements (exact)
maps, craters ─ lava, digging, exposure ─> shares, age ───┴─> grains ─> reflectance in any band
```

| Step | Rule | Exact or approximate |
|---|---|---|
| Minerals (`minerals.ts`) | 45 minerals with formulas; mass shares are stored; elements follow | Exact: adds to 100 % within 1e-9 |
| Bulk to rocks (`crust.ts`) | One melting rule: C = C0 / (D + F (1 - D)), one set of D for all worlds. Small, dry, iron-bearing melts float plagioclase; reduced carbon-rich ones float graphite. Oxides become minerals in the usual norm order | Balance exact. D for the main oxides is a fit; the melting rule ignores pressure |
| Layers (`strata.ts`) | Lava on upper crust on lower crust on mantle; crust 38 km on average, thicker under high ground | Approximate: two crust layers with fixed split |
| Digging | A crater brings up rock from as deep as a tenth of its first cavity's width, shallow rock counting more. Walls show the layers in place. Peaks show rock from 0.086 D^1.03 km. The blanket thins as r^-3 and mixes with local soil | PRIOR scaling rules, exact bookkeeping |
| Flooding (`height.ts`, `strata`) | Old craters, then lava up to a level where the crust is thin and the region is low, then young craters | Approximate: level is a smooth field, not a flow solve |
| Lava kinds | Each flow draws its own titanium; flow fronts are ragged down to the pixel | OURS; distribution set to the published spread |
| Colour (`optics.ts`) | Hapke's grains and mixing. Iron made by exposure coats each grain. Impact glass hides crystals | Form as published; absorption strengths PRIOR; eight constants fitted to four lunar soils |
| Exposure | Ground ripens with impacts received; rays, steep slopes and rocks are fresher | Approximate |
| Long rays (`rays.ts`) | The few young large craters throw streaks out to 9-20 radii | OURS |

**What other jobs can read.** `strength(mix)` gives resistance to wear (basalt 1, ice under 0.08), `christiansen(mix)` the thermal feature, `density(mix)`, and each component's melting point and iron content for lava colour. `planet-land` and `planet-lava` do not read them yet.

**Changed in place.** `craters.ts` is the land job's newer version with three added lines. `SPECTRA` in `materials.ts` stays for worlds without minerals: Earth-like, ocean, lava. The Moon-like, Mars-like and icy presets here no longer use it. The body record of `planet-kinds` was not pushed when this was written; `Bulk` in `crust.ts` is the piece it should absorb.

## 2. Ways of looking

All are options of the one camera. Six of them read the same few numbers at the hit point (`probes.ts`); the colouring is in `develop.py`.

| Way | How it is made | Honest limits |
|---|---|---|
| True colour | ten visible bands, eye response, film curve, 4.5 % lens glare | white is this star's light on a white plate |
| Raised colour | each pixel's colour ratio to the disc's mean goes to a stated power; brightness untouched | the power is written on the picture |
| Band ratios | red 750/415, green 750/950, blue 415/750 nm, lighting taken out | stretched between the 1st and 99th hundredth |
| Iron and titanium as Clementine found them | the published rule applied to our light | constants PRIOR |
| Near-infrared bands | depth at 1 and 2 um, brightness at 1.55 um | band centres do not shift with iron |
| Thermal infrared | wavelength of the silicate feature | mean by volume, no temperature effect |
| Gamma rays | elements of the top half metre, blurred over the sphere: 150 km (Moon, low orbit), 540 km (Mars) | no counting noise; widths PRIOR |
| Neutrons | absorption cross-sections; braking by hydrogen | shape of the hydrogen law PRIOR |
| X-rays | primary fluorescence under a 15 MK flare, by day only | no scattering or second fluorescence; flat soil |
| Radar, 70 cm | loss from FeO + TiO2, blocks from young craters, speckle of 12 looks | brightness scale is relative |
| Any element | share by mass with a scale | exact for the model |

## 3. Checks

`node --test tests/elements.test.ts` runs 15 tests, all pass. `node check.ts moon` prints this table.

| Moon-like | Generated | Published |
|---|---|---|
| Lava cover, near and far half | 24 %, 1.4 % | 31 %, 2 % (PRIOR) |
| Highland FeO, Al2O3, TiO2 | 4.2, 27.0, 0.31 % | 4.5-5, 28, 0.43 |
| Sea FeO | 17.4 ± 1.3 % | 18-22 in rock, 14-18 in soil (PRIOR) |
| Sea TiO2: middle, 90th, highest | 4.3, 7.8, 10.5 % | under 2 to 12.6 |
| Sea Al2O3 | 8.3 % | 8-10 in rock, 10-14 in soil (PRIOR) |
| Thorium, hot province, mean and highest | 3.0, 6.8 ppm | about 5, 12 |
| Thorium, far highlands | 0.30 ppm | 0.3 inner, 1 outer |
| Reflectance at 750 nm, highland, sea | 0.21, 0.087 | 0.16, 0.08-0.10 (PRIOR) |

Iron has the two separate peaks it should: highland at 2-6 % FeO, seas at 16-18 %.

| | Mercury-like | Measured | | Mars-like (within 45 degrees) | Measured |
|---|---|---|---|---|---|
| Mg/Si | 0.45 (0.26-0.66) | 0.1-0.8 | Iron | 15.5 % (13.9-17.5) | 14 (PRIOR) |
| Al/Si | 0.23 (0.19-0.30) | 0.1-0.4 | Silicon | 20.8 % (19.3-22.8) | 18-22 |
| Ca/Si | 0.22 | 0.24 ± 0.05 | Water by hydrogen | 3.6 % (2.2-5.6) | 1.5-7.5 |
| S/Si | 0.097 | 0.092 ± 0.015 | Chlorine | 0.57 % | 0.2-0.8 (PRIOR) |
| Fe/Si | 0.065 | 0.077 ± 0.013 | Potassium | 3100 ppm (2100-5100) | 2000-6000 |
| Sodium | 2.8 % | 2.9 ± 0.1 | Thorium | 0.57 ppm (0.38-0.97) | mean 0.6 |
| K, Th | 1110, 0.22 ppm | 1150 ± 220, 0.22 ± 0.06 | K/Th | 5500 | 5300 |

**How much of this is earned.** The Mg/Si and Al/Si ranges, the K/Th spread, the An96 plagioclase and the lunar iron came out of the melting rule. The *mean* iron, sodium, potassium, thorium and sulphur of Mercury and Mars did not: their bulk values were changed once after the first comparison, and the Martian water is put in by hand. The first Mars run gave 17.2 % iron and 0.37 ppm thorium.

**Clementine's rule on our light** finds the iron we put in with an rms error of 1.4 % FeO (0.6 too low on average, correlation 0.99) and titanium within 0.42 % TiO2 (0.98). This is a check of consistency, not proof: the soil brightness ratios we fitted to were worked out from the same rule, from memory.

## 4. What we must build

"Screen" is 3024 x 1890, 5.7 M pixels. Costs are operation counts, not timings; no GPU version exists.

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Distance | Needs | Cheapest that looks right; better |
|---|---|---|---|---|---|---|---|---|
| Rocks of a world | `crust.ts`, `minerals.ts` here | reading the shared body record | bulk chemistry | 8 components x 17 elements: 0.5 kB | under a millisecond of CPU arithmetic (about 1e4 operations) | all | `planet-kinds` | preset rocks; melting per province |
| Colour tables | `table()` in `optics.ts` | upload as a small buffer | components, bands | 8 x 9 ages x 10 bands x 2 numbers x 4 B = 5.8 kB a world | about 1e5 operations, once | all | rocks | 3 bands and 5 ages: 1 kB; all bands |
| Share channels | page channels `planet-surfaces/height.ts` (`C.lower`, `C.deep` added) | 8-bit packing | maps + craters + seed | 2 more channels: +2 B a texel at 8 bits, 9 kB a page, 9 MB for 1024 pages | about 30 operations a crater a texel on top of the bake | under 100 radii | pages, craters | lava and lower crust only; mantle too |
| Province maps | closed noise in `shares()` | storing them, not summing noise per pixel | seed | 6 x 256^2 x 4 B = 1.6 MB a near world | baked once: about 60 octaves a texel, 3.5 G operations | globe and closer | rocks | as maps; edge detail from two octaves at the pixel |
| Ground colour | hand-chosen paint `materials.ts` | table reads in the solid pass | shares, age | none | 8 components x (2 reads + 6 operations) a band: about 700 operations a pixel for 10 bands, 4 G a full screen; no noise once provinces are stored | all | above | 4 components, 3 bands: 80 operations; reference |
| Element view | none | a mode of the same pass: shares x matrix, then a ramp | shares | none | 8 multiply-adds a pixel for one element | all | shares | same |
| Raised colour, ratios | none | a step in the picture chain | disc mean colour | 16 B | about 40 operations a pixel | all | ground colour | same |
| Gamma, neutron view | `wide()` here | nothing on the GPU but a map read | shares | 6 x 50^2 x 17 x 4 B = 1 MB, made on demand | 13.8 k places, each blurred once: 1 to 20 M weights, CPU | globe | shares | one element at a time: 60 kB |
| X-ray, radar | `xrays()`, `radar()` | short closed fits | shares, flare | 1 kB | X-ray about 1.5 k operations a pixel as written; a fit in two angles about 60 | globe | shares | the fit |
| Long rays | `rays.ts` | baking into the exposure channel | 5 to 15 craters a world | none | 34 streaks a crater at bake, none a frame | globe and closer | pages | baked |

**Settings.** Reference: ten bands, eight components, provinces summed per pixel. Default: provinces stored, the four strongest rocks at a place, five ages. Cheap: three rocks. Measured on random ground (`cheap.ts`, 100 places a world) against the reference, change of reflectance:

| | Moon | Mercury | Mars | Sulphur | Carbon | Metal | Ice |
|---|---|---|---|---|---|---|---|
| four rocks, rms | 0.6 % | 0.2 % | under 0.01 % | under 0.01 % | 0.02 % | under 0.01 % | 0.7 % |
| three rocks, rms | 1.0 % | 0.2 % | 3.4 % | 1.3 % | 0.1 % | under 0.01 % | 3.3 % |

Over the whole Moon-like picture four rocks change a pixel by 0.3 % on average and 3.5 % at the worst hundredth, along shores (`cheap-setting.png`, difference shown 30 times). Two rocks fail (up to 28 % rms). Not tested: motion between settings; storing one mixed colour per texel.

**Measured on this machine** (one processor thread, Node, this reference code): a 1600 x 1600 globe with 4 rays a pixel takes 6 to 10 minutes and bakes about 2000 pages. That says nothing about a graphics card.

### Build order
1. Share channels in the pages, colour tables, and the four-component mix in the solid pass, on the Moon-like body.
2. Stored provinces, then element view and raised colour (both nearly free).
3. Mars-like and Mercury-like, then ices and sulphur.
4. Gamma, neutrons, X-rays, radar as observatory modes.
5. Strength into erosion, melting point and iron into lava.

## 5. What gives the pictures away, and what to try next

See the images README for the target list. The largest faults left:
- Lava seas are ponds with nearly one level each; real ones slope, have wrinkle ridges in arcs, and thin edges. A flow solve on the map would fix all three.
- Highlands are 30 % too bright, because our crust is a little too pure and the soils too young-looking.
- Mars's dark ground is too pale from space. The rock is dark enough (0.10 at 0.55 um against 0.17 for dust); the borrowed plain air model and its haze wash it out. `planet-air` should replace it.
- Crater walls close up have zigzag terraces, and a few old scarps end in hard edges. Both come from the shared crater and height code.
- Icy cracks and chaos are the older shapes of `planet-surfaces`; only their substance is new.
- Close to the ground the soil is one mixture; single minerals and rock kinds are not yet told apart by boulder.
- Carbon, metal and theory worlds follow published ideas, but nobody has seen one.
