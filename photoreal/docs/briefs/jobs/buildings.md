# Job buildings

If branch cloud/buildings already exists on origin, an earlier run was cut off: read it, keep what is sound and go on from there. Do not begin again and do not force-push. Commit and push every half hour of work, so that a stop loses nothing.

Your job is buildings: one procedural builder that makes a cottage, a castle, a pyramid, a tower block and their ruins from the same rules, and makes them look real.

Run git fetch origin, then read CIVILISATION.md (your brief), COMMON.md, LOOK.md and PLANETS.md in photoreal/docs/briefs/ and photoreal/docs/planet-architecture.md and universe-architecture.md on origin/cloud/research-base. Work on branch cloud/buildings, started from origin/cloud/living-places, pictures on cloud/buildings-images. Push early and often, only to your two branches: no main, no force pushes, no pull requests, no comments. Never ask or wait: decide and note it.

The owner: 'buildings, houses, villages, towns, cities. And the style of them can change depending on where they are and the biome and the climate', 'quaint English villages', 'the equivalent of some Manhattans or Singapores', 'lighthouses', 'also ruins', 'castles, historical sites and pyramids'. Later the same system must serve aliens, who may be as strange as we like, and outposts.

Ownership: you own everything from the plot up: structure, walls, roofs, openings, floors and simple rooms behind windows, yards and garden walls, bridges and lighthouses as structures, monuments, wear, repair and ruin; and simple boats as built things. cloud/settlements (starting with you) owns plots, ways and history: agree on one small interface early (plot outline, slope, access, use, date, wealth, climate, materials to hand, state of repair), read its file if it is pushed first, or write it if you are first. Stone, soil and plants come from cloud/rock-look, cloud/ground-history, cloud/plant-kinds and cloud/niches (moss, ivy, trees in ruins). Keep your work in separate modules so it merges easily.

Build:
1. A building as answers to needs: use, household or crowd, body size, plot, slope, weather, material strength, labour, wealth, habit of the people. Structure first: it must stand by its own load paths. Roof pitch by rain and snow, wall thickness by heat and cold, openings by sun, wind and glass to be had, height by land price, material and lifts. No style list by country: style falls out of answers plus a seeded set of habits.
2. Materials as built things: rubble and cut stone with courses and bonds, brick, timber frames that lean, mud brick, thatch, slate and tile that lap, lime wash, iron, concrete, steel and glass. Each laid piece by piece near by, with a stored average farther off, so a wall never stretches or repeats.
3. Kinds to prove it: a thatched and a slate cottage, a farm, a row of town houses, a parish church, a castle, a stilt house by a warm sea, a courtyard house in a dry land, a snow-country house, a mud-brick tower house, a pyramid, a temple with columns, a lighthouse, a mill, a warehouse, a glass tower, a crowded housing block, a wooden fishing boat and a freighter.
4. Age: rain stains, soot, sag, patched roofs, moss by shade and wet, additions by later owners. No two alike without a cause.
5. Ruin: the same building with years without repair, in the order things truly fail: roof covering, timbers, floors, wall heads, walls; stone robbed for other houses; soil, shrubs and trees moving in. Any building at any year.
6. Signs of use: smoke, stacked wood, washing, worn steps, lit rooms (night light is its own option, off by default).
7. One first test that the system can leave Earth: a dwelling for a body with six limbs and no hands above a metre, and one for a flier, from the same rules.

Faults to avoid: boxes with pictures of windows, everything square and clean, toy scale, stamped rows, stripes, flat glass, plastic thatch, ruins that are only holes cut in a wall, film-set castles.

Research first, 20 to 25 sources: shape grammars and procedural facades, structural checks in procedural building, traditional building by climate and material, timber framing, masonry bonds, thatch and slate, castle and church building, pyramid and temple building, how buildings decay, weathering in rendering, interior mapping for windows, tall building structure. List them. No imported models, scans or photo textures; plans and photos are only for study and checking, and no real named building is copied. Read the methods and write our own code; run no downloaded code.

Pictures, 1600 px wide or more: first, early, a grey sheet of all kinds to one scale beside a person-sized post; then each kind whole and close in its own land and weather; one cottage by 24 seeds; one house in six climates; one abbey-like building at 0, 20, 100, 300 and 1000 years without repair; a village lane at eye height; a tower street from below; full 3024x1890 frames of the best three; one clip from a kilometre to a door latch with no visible switch, at 24 frames a second or more. Judge every picture at full size against LOOK.md and say plainly what is still wrong. Do not present a weak one as good.

Cost: counts at 3024x1890 (triangles, instances, reads and steps per pixel, memory), not frame rates. Target is an ordinary laptop with portable WebGPU only. Detail follows size on screen.

Do at least five rounds of research, build, picture and judgement. Finish with a document in photoreal/docs/objects/, unit tests (including that every building stands), and a plain list of what works, what does not and what the engine must build. No secrets, local paths or personal names of the owner in anything you push.
