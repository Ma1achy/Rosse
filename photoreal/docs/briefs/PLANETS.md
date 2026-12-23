# PLANETS: shared rules for the second planet round

Read `COMMON.md` and `LOOK.md` first. The owner liked the first surfaces and wants much more: proper volumetric clouds, better air seen from space, scattered surface detail, real waves and craters, and every kind of world, from ordinary to extreme.

**One system.** A body is one record of physical values, never a named special case: mass, radius, spin and tilt, shape, age, star light and its spectrum, tidal heat, composition, layers (each solid, liquid, gas or cloud, with its substance), magnetic field, seed. Everything drawn follows from it: gravity, temperature, pressure, what freezes, condenses, melts or flows, winds, relief, craters, colour. Names such as "Mars-like" are presets of the record. The record is owned by `cloud/planet-kinds` (`photoreal/tools/objects/planet-kinds/body.ts`, with a Python reader); until it is pushed, use the fields above and adapt later.

**What exists.** `cloud/planet-surfaces` (craters, height, climate, materials, sea, heat, pages; TypeScript) and `cloud/planet-atmospheres` (spectral truth tracer, cheap air, cloud volumes, weather by place, time and seed, giants; Python). Read both documents and code, start from them, improve in place, and do not write a second version. Fetch them again before you finish.

**Engine.** One octree, one march, one camera. Solid ground follows the choice made in `planet-surfaces.md`. Per frame, only cheap reads: closed forms, seeded fields and stored maps; the planet's own maps are made on the CPU, see below. The same seed and time always give the same world. Detail continues from globe to standing height with no pop, box, visible repeat or texture swim. Give costs as steps, samples, memory and passes for 3024x1890.

**Each planet gets its own maps, made on the CPU.** Owner's decision. When a world is about to matter, a background worker (TypeScript or Rust to WASM and native, never blocking a frame) runs a proper model from the record and seed and stores the result: plates and uplift, erosion with rivers and sediment, ocean basins, a simple but real climate model (heating by latitude and season, winds, jets, moisture, rain shadow, currents, ice and snow, cloud type and cover), and crater history. So real simulation is allowed here, at map scale. The GPU reads the maps and adds finer detail that agrees with them: the map says where rivers, storms and dunes are; the seeded detail says what they look like up close.
- Coarse maps first (well under a second), then finer ones as the camera nears, swapped without a pop. A far planet needs only a colour and phase curve.
- Same record and seed give the same maps on every machine; say how that is guaranteed (fixed step counts, no thread-order effects).
- Weather keeps moving: store climate, statistics and a set of flow fields, and let the time-dependent weather follow them. Do not store endless frames.
- Report CPU seconds per stage on one core, map sizes, memory and disk cache per planet, and what happens with twenty planets near.
- `cloud/planet-land` owns the land maps, `cloud/planet-clouds` the climate and weather maps, `cloud/planet-giants` the banded flow, `cloud/planet-ocean` the sea and the shared wind field (`photoreal/tools/objects/planet-wind/`) that everything moving reads, `cloud/planet-plants` all vegetation, `cloud/planet-aurora` magnetic fields, aurora and airglow, `cloud/planet-air` clear air, haze and twilight, `cloud/planet-lava` molten ground and volcanoes, `cloud/planet-moons` moons and strange worlds as finished places, `cloud/planet-elements` what the ground is made of, `cloud/planet-kinds` the record and the worker's stage order. Compare the climate maps with real ones for Earth (temperature, rain, wind, cloud cover) and Mars.

**Truth.** The range matches measurements, spacecraft pictures and published simulations. For worlds nobody has seen, stay inside published theory and label them theoretical. Name sources.

**Pictures.** Full-colour PNG, at least 1600 px, linear floats kept, camera exposure with glare, no survey stretch. Put a real photograph you studied beside yours in your own notes each round, and list the three worst faults. Never publish other people's pictures.

**City lights (optional, later, with the real solar system).** A planet may carry a layer of artificial light. It is off by default and never appears by itself on a generated world: only a user, or a preset such as today's Earth, turns it on. It is not to be built now, but leave room for it. The layer is a map of emitted light (strength, spectrum by lamp type, how much goes upward) on the same terrain, placed by coast, river, slope and climate when no real map is used. Everything else must follow from the light already in the engine: glow on cloud bases, domes of light over towns from the ground, stars and the Milky Way washed out by a brighter sky, lights dimmed and reddened through haze and seen past the day-night line from orbit. So air, cloud and ground must accept light that starts at the surface, not only from the star and sky.

## Compare with the real thing, every pass (owner's rule)

- **For every kind of world, look at real pictures and measurements before drawing and again before each push.** Probes and orbiters (Voyager, Galileo, Cassini, Juno, New Horizons, Messenger, Magellan, Mars and lunar orbiters and rovers, Dawn, Rosetta, Hayabusa2), telescopes (Hubble including its yearly outer-planet maps, Webb, large ground telescopes) and good amateur astrophotography. For Earth-like worlds: weather satellites, astronaut photographs, ground and aerial photographs.
- **Use measured data for numbers:** wind against latitude, albedo and spectra, haze, temperatures, ring optical depth, topography, crater counts, cloud cover and sizes.
- **Mind the processing.** Many famous pictures have raised contrast or false colour. Prefer true-colour versions for colour (Neptune is paler than the classic Voyager picture; Uranus and Neptune are close in colour) and use the stretched ones for structure. Say which was used.
- Pictures guide the look and check it. They are never pasted in as texture, and downloaded ones are never committed or pushed: list source, date, and what each one taught. If a site cannot be opened, say so and do not claim to have looked.
- **Each round, write down the three clearest differences from the real pictures, and fix those first.** Generated worlds should be as varied as the real ones, not copies of them.

**Faults seen in the first weather pictures (23 Dec 2026), to fix by whichever job owns them:** Neptune nearly featureless, needs faint bands, bright methane cloud streaks and limb haze; Jupiter's colours all one tan, needs the real range from white zones through brown belts to blue-grey hot spots, with comb-like teeth on the red spot's edge removed; Saturn without rings, its polar hexagon too flat a patch; Earth's cloud torn into even scraps, needs large smooth systems, clear regions and soft cirrus; aurora rays too straight and evenly spaced, needs folded curtains; lava fountains identical and in a row, plains too flat, crust plates raised like flakes.

**Everything is procedural.** The owner's words: "everything should be procedural, the rocks, trees, vegetation, flowers etc". Shapes, bark, leaves, petals, stones, soil, snow, water, clouds and their surface detail all come from code, a seed and physical or biological causes.
- No imported models, scans, photo textures, texture packs or drawn image maps, not even as a starting point or a fallback. Real photographs are for looking and checking only.
- Measured numbers are welcome as parameters: spectra, sizes, leaf angles, joint spacings, growth rates.
- Variety comes from the parameters, not from a list of finished pieces: two oaks or two boulders are never the same, and a new species or rock is a new set of numbers, not new code.
- The same seed and place give the same thing on every visit and at every level of detail. Stored meshes or pages are caches made from the seed, and may be thrown away and made again.
- Learned models may not make content.

## Photoreal, not cartoonish (owner's rule, 23 December)

The owner: "keep working on the planets and geology and scatter and ground and features etc and make everything photorealistic and not cartoonish". This covers planets from orbit, land, rock, soil, loose cover, water, ice, plants, air and weather. A picture that reads as a painting, a toy, a clay model or a game from ten years ago is not finished, however right its physics.

What makes ground look like a cartoon, and the cure:

1. **One size of bump.** Real ground has parts at every size: cliff, block, cobble, gravel, sand, dust. Give each size its own shape and its own law for how many there are; do not add one more octave of the same noise.
2. **Shapes with no cause.** Every form needs a maker: joints and bedding break rock into blocks, wind carves on one side, water sorts by size, frost lifts, gravity piles at the angle of rest. Before drawing a form, name what made it and which way it faces.
3. **Clean, strong, even colour.** Measured rock and soil is mostly dull: low saturation, brightness from about .05 to .45, with small changes from grain to grain. Strong colour belongs to thin, rare places. Start from measured reflectance, not from a colour picker.
4. **Parts that sit on top of each other instead of in each other.** Stones are part buried, with dust banked against one side, a damp or dark contact, and fines in the gaps. Nothing floats, and nothing meets the ground on a clean line.
5. **Hard, even borders between kinds.** One material gives way to the next through mixing, tongues and islands, driven by slope, height, wetness and shelter.
6. **Light that does not reach into things.** Needed: sky light blocked in cracks, light bounced off the ground onto undersides, soft shadow edges that widen with distance, light passing into snow, ice, leaves and thin rock edges, and a rough-surface law that keeps a full-lit plain from darkening at its rim.
7. **Copies.** The same boulder, hoodoo, mesa, tree or crater twice in a view gives it away. Vary the cause (rock strength, age, tilt), not only size and turn.
8. **Everything new and clean.** Add age: varnish, lichen, stains below seeps, rounded old edges beside sharp fresh breaks, litter, tracks of water.
9. **Emptiness.** A bare plain has some thing every few steps. A finished view has a near, a middle and a far part, each with its own detail, and haze that joins them.
10. **Exposure.** Expose as a camera would for the place. Snow keeps its texture and is not a white hole; shadow is lit by the sky and is not black.

Faults seen in our own pictures today, to be fixed by whichever job owns them:

- glacier ice and snow: plaster, with round holes and floating stones; needs light inside the ice, blue only in depth and cracks, dirt bands, wind crust, glints from grains
- old snow: popcorn bumps with knife ridges
- obsidian: waves of cloth with contour steps; needs curved shell-like breaks, sharp edges, a clear mirror shine, dust in hollows
- slate: wire cracks and spikes standing up; needs stacked thin sheets broken along their planes
- salt: doubled ridge lines; needs polygon plates with crusted, broken rims
- sandstone and limestone: round holes punched at random; pits should follow bedding and shelter
- granite and basalt soil: sharp spikes and pinched lumps
- hot springs: ragged pool rims, trees as bare poles
- hoodoos and mesas: too alike; dunes: too soft, with no slip faces or ripples close by
- Titan: one flat orange with a hard horizon; storm clouds: folded foil

**The test, every round.** Put the picture beside three real photographs of the same kind of place, at the same size, or, if no photograph can be opened, beside the measured facts for it. Write what a geologist would call wrong and what a photographer would. Fix the worst first. Photographs are for checking only: never commit them and never use them as textures.
