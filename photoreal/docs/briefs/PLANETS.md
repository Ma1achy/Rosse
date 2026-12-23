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
- `cloud/planet-land` owns the land maps, `cloud/planet-clouds` the climate and weather maps, `cloud/planet-giants` the banded flow, `cloud/planet-ocean` the sea and the shared wind field (`photoreal/tools/objects/planet-wind/`) that everything moving reads, `cloud/planet-plants` all vegetation, `cloud/planet-kinds` the record and the worker's stage order. Compare the climate maps with real ones for Earth (temperature, rain, wind, cloud cover) and Mars.

**Truth.** The range matches measurements, spacecraft pictures and published simulations. For worlds nobody has seen, stay inside published theory and label them theoretical. Name sources.

**Pictures.** Full-colour PNG, at least 1600 px, linear floats kept, camera exposure with glare, no survey stretch. Put a real photograph you studied beside yours in your own notes each round, and list the three worst faults. Never publish other people's pictures.
