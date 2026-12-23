# PLANETS: shared rules for the second planet round

Read `COMMON.md` and `LOOK.md` first. The owner liked the first surfaces and wants much more: proper volumetric clouds, better air seen from space, scattered surface detail, real waves and craters, and every kind of world, from ordinary to extreme.

**One system.** A body is one record of physical values, never a named special case: mass, radius, spin and tilt, shape, age, star light and its spectrum, tidal heat, composition, layers (each solid, liquid, gas or cloud, with its substance), magnetic field, seed. Everything drawn follows from it: gravity, temperature, pressure, what freezes, condenses, melts or flows, winds, relief, craters, colour. Names such as "Mars-like" are presets of the record. The record is owned by `cloud/planet-kinds` (`photoreal/tools/objects/planet-kinds/body.ts`, with a Python reader); until it is pushed, use the fields above and adapt later.

**What exists.** `cloud/planet-surfaces` (craters, height, climate, materials, sea, heat, pages; TypeScript) and `cloud/planet-atmospheres` (spectral truth tracer, cheap air, cloud volumes, weather by place, time and seed, giants; Python). Read both documents and code, start from them, improve in place, and do not write a second version. Fetch them again before you finish.

**Engine.** One octree, one march, one camera. Solid ground follows the choice made in `planet-surfaces.md`. No heavy simulation at run time: closed forms, seeded fields, small tables and short precomputes. The same seed and time always give the same world. Detail continues from globe to standing height with no pop, box, visible repeat or texture swim. Give costs as steps, samples, memory and passes for 3024x1890.

**Truth.** The range matches measurements, spacecraft pictures and published simulations. For worlds nobody has seen, stay inside published theory and label them theoretical. Name sources.

**Pictures.** Full-colour PNG, at least 1600 px, linear floats kept, camera exposure with glare, no survey stretch. Put a real photograph you studied beside yours in your own notes each round, and list the three worst faults. Never publish other people's pictures.
