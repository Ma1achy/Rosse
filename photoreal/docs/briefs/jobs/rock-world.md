# Job rock-world

If branch cloud/rock-world already exists on origin, an earlier run was cut off: read it, keep what is sound and go on from there. Do not begin again and do not force-push. Commit and push every half hour of work, so that a stop loses nothing.

Your job is rock-world: the owner's dark, hot, high-pressure world of living rock, and the sound view that reveals it.

Run git fetch origin, then read ROCK-WORLD.md (your brief: the owner's design word for word, then checked numbers and open points), COMMON.md, LOOK.md and PLANETS.md in photoreal/docs/briefs/ and photoreal/docs/planet-architecture.md and universe-architecture.md on origin/cloud/research-base. Work on branch cloud/rock-world, started from origin/cloud/alien-lands, pictures and clips on cloud/rock-world-images. Push early and often, only to your two branches: no main, no force pushes, no pull requests, no comments. Never ask or wait: decide and note it.

Ownership: you own this kind of planet, its spawn rule, its living things and the sound view as a general view mode. Reuse, do not rewrite: life-core on cloud/alien-lands for every body (extend it by numbers and materials), rock and columns and lava from cloud/faults-and-fire, cloud/rock-look, cloud/crags and cloud/planet-geology, dense air from cloud/planet-air-2, movement from cloud/motion. cloud/other-life owns the table of chemistries: give it a row for silicones in supercritical carbon dioxide and read its table. cloud/star-life owns Astrophage: this world is one of its quarry worlds. Several of these are running now: use what is pushed and keep your work in separate modules so it merges easily.

Build:
1. The planet: spawn rule from the planet record alone, pressure and density by depth, the cause of the dark, vents and lava, basins as the places of life, dust that hangs in dense air.
2. The sound view: pulses that spread at the speed of sound, late echoes, strength by hardness, roughness and angle, sharpness by pitch, fading memory, many sources at once (creatures, falls, vents, footsteps), a labelled colour key. One view mode of the one renderer that would work on any world with air, water or solid ground. Test it against simple shapes with known echo times.
3. The rock people: bodies of interlocking plates that grew, with growth layers, mended cracks, veins and joints that work; radial, many-limbed, squat under 2 g. At rest they must pass for scenery; moving, they must have great weight and no sliding plates. No eyes, no face, no tell. Individuals differ by age, mineral and history. They build: show what they make and why.
4. The rest of life: pebble grazers, crystal forests on vents, reef-like living cliffs, hills that are the dead, whose number follows from the lives lived there.
5. Sound itself: from the same bodies and the same physics, a short synthesised track for each clip with chords, knocks, vents and echoes that agree in time with the picture. Our own synthesis, no samples.
6. Never mark which boulders live, in any view or in the inspector.

The look: near dark is hard. Form must read by lava light, by sound and by heat, and not by a fake moonlight. Basalt, glass and mineral veins are real materials. Heavy air shimmers by bending light, computed and not a wobble filter. Faults to avoid: rock men with faces and fists, golems of stacked boulders, toy blocks, neon crystals, a wireframe or a green radar look, flat black frames.

Research first, 20 to 25 sources: supercritical carbon dioxide as a solvent, silicones and their stability, sound in dense carbon dioxide and its loss by pitch, acoustic imaging and bat and dolphin sonar, seismic hearing in animals, Venus surface light and optics, refraction in dense air, biominerals and shell growth, dry stone building, acoustic rendering. List them. No imported models, scans, photo textures or recorded sounds; photos are only for checking. Read the methods and write our own code; run no downloaded code.

Pictures, 1600 px wide or more: first, early, one sheet of the same basin by eye, by heat and by sound; then a plain and a basin floor, a vent with its crystal forest, a living cliff, a hillside of ancestors, three rock people at rest among true boulders (do not say which are alive on the picture, only in a separate text file), one close, a group building; the planet from orbit; full 3024x1890 frames of the best three; two clips with sound at 24 frames a second or more: one knock spreading across a basin, and a boulder that turns out to be somebody. Judge every picture at full size against LOOK.md, and every clip frame by frame, and say plainly what is still wrong. Do not present a weak one as good.

Cost: counts at 3024x1890 (triangles, instances, reads and steps per pixel, memory), not frame rates. Target is an ordinary laptop graphics chip with portable WebGPU only. Detail follows size on screen, with no pop.

Do at least five rounds of research, build, picture and judgement. Finish with a document in photoreal/docs/objects/, unit tests, and a plain list of what works, what does not and what the engine must build. No secrets, local paths or personal names of the owner in anything you push.
