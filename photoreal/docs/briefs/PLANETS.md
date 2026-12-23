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

## Ground comes from its history (owner's design, 23 December)

The owner: do not treat each material as its own procedural shader. Couple materials to the environmental processes that made them, so the same rock comes out differently on Earth, Mars, Titan or an invented world. "The distinction is between generating something that looks like sandstone and generating sandstone-like morphology because the environmental conditions favour its formation and erosion."

**Where we stand.** Already caused: rivers, slopes, glaciers and dunes on the maps; the colours of hot springs from water temperature; crater counts from surface age. Not caused: a material's cracks, holes, coats and stones are typed in by hand in its record (`land-kinds/matter.ts`), and a table picks which land and which record a place gets. That last link is to be replaced.

**The chain.** World -> conditions at a place -> history -> surface. One chain for all worlds, with no branch for a named planet.

1. *World*: gravity, air (pressure, density, make-up), sunlight and its cycle, which liquid can exist, volatiles, crust chemistry, inner heat, age, life or none.
2. *Conditions*, from the CPU maps, once per page: temperature and its daily and yearly swing; crossings of the melting point of whatever liquid is there; rain and run-off; evaporation against supply; wind drag against the threshold to move grains, with its main directions; impacts since the surface was laid; uplift, burial and erosion rate, hence how long this face has been bare; hot water nearby.
3. *History*: a short ordered list of episodes, each with a process, a strength, a length of time and a direction. Order matters: sand laid, buried and cemented, lifted, cut by water, dried, then blasted by wind. Older marks survive only where younger ones have not removed them.
4. *Surface*: each process is one operator that changes the same ground state: height, crack sets, grain and stone sizes, rounding, cement or strength, coats, minerals, wetness, loose cover. The renderer reads that state and knows no process names.

| Process | Needs | Leaves |
|---|---|---|
| Drying | fine sediment that shrinks, and a liquid that comes and goes | crack plates whose width goes with layer thickness; curled edges when thin |
| Wind abrasion | an atmosphere, grains it can move, time | polished faces and grooves on the windward side, undercut bases, lag stones |
| Frost cracking | pore liquid, and time spent in the cracking range below its melting point; crossings alone are not enough | angular blocks along joints, scree, sorted ground where it also thaws |
| Heat stress | a large, fast temperature swing; works without air | thin flakes, split boulders |
| Chemical precipitation | a dissolved mineral and a cause to drop it: evaporation, loss of gas, cooling | terraces, crusts, cement, veins, varnish |
| Volcanic cooling | melt, thickness, cooling rate, gas, water or air | columns (faster cooling, thinner columns), glassy skin, bubbles, clinker |
| Hot-water flow | heat, liquid, open cracks | mineral zones ordered by temperature; living mats only where the world has life |
| Small impacts | little or no air, time | broken fine soil whose depth grows with age, rounded edges, glass, darkening |
| Rain and run-off | a liquid that falls, slope, gravity | rills, sediment sorted by size, washed gravel, bare rock |
| Chemical decay | liquid, warmth, time | clay, rounded core stones, rust, soil depth |

**Rules.**
- *Similar shapes can have different causes.* Crack plates come from drying, from cooling ice and from salt. Use one crack-pattern operator with different drivers, scale and depth.
- *Use ratios, so that other worlds follow without tuning:* wind drag over the threshold drag, bed drag over what moves a grain, fall speed over turbulence, crack spacing over layer depth, erosion rate over weathering rate. Gravity, density and viscosity enter there. Give the source of each law, its range, and say where it is stretched beyond it.
- *A process with no means must leave nothing:* no drying cracks where no liquid was ever present, no wind polish without air, no frost blocks without a liquid that froze, no mats without life. These are tests.
- *It must stay cheap.* Not a simulation while running. Conditions and history are solved on the CPU per page, in the background, and kept as a few small maps. The operators are closed forms or short passes when a tile is made. The picture reads the finished state.
- *Same seed, same ground*, at every distance and on every visit. Where an operator's marks are smaller than a pixel, their mean colour, shade and roughness must carry on.
- *Looks still decide.* If a true cause gives a poor picture, find the missing process or the wrong strength; do not paint over it.

## Suns: light at every point, eclipses, and more than one star (owner's direction, 23 December)

The owner: "Is the light from a sun onto the planets like per pixel or whatever so you get proper sunsets and occlusion of the sun? ... We also need to support binary and triple etc stars and planets having multiple suns lighting them". `cloud/many-suns` owns the shared module, together with `cloud/sky-light` for the sky's own light; every other planet job reads the light through it and never keeps its own single `sun` direction.

They made the first part exact: "By per pixel I meant like if half the sun is covered by an object / planet you get the correct visual effects". So a partly covered sun is the main case, not a detail:
- the sun itself is drawn with the bite taken out of it, its edge the true outline of what covers it (a ridge, a moon's limb, a planet with air glowing round it), and its glare in the lens shrinks and changes shape with the part still seen;
- the light on every point falls by the part covered, weighted by limb darkening and colour, so the light turns slightly redder as only the edge is left;
- shadows change shape: a crescent sun gives edges that are sharp one way and soft the other, and small gaps between leaves throw crescents on the ground;
- the soft edge of a moon's shadow is right across land, sea, cloud and air, seen from the ground and from space;
- at full cover: corona and bright gas at the rim, stars and planets out, twilight colours all round the horizon, and the air lit from outside the shadow;
- the size of the cover against the sun decides ring, total or a small dot in transit, from the real distances at that place.

And then: "objects like trees / leaves covering the sun and clouds should work realistically also". So covers are solid, leafy or cloudy, and the same share-of-the-disc rule holds for all three:
- *Trees and leaves.* Looking at the sun through a crown: single leaves and twigs cut the disc sharply, bright points flicker as the crown sways, glare grows and shrinks with the part seen, thin leaves near the sun glow yellow-green with light passing through, edges are rimmed. On the ground: near leaves give sharp shadows, high ones melt into round or crescent images of the sun, and the pattern moves with the wind. Far crowns: share of light let through from leaf area and clumping by direction, with the same average as the near form, so a wood neither brightens nor darkens between levels. Beams stand in mist between trunks.
- *Clouds.* Thin cloud leaves the disc visible with a soft edge and a bright ring round it, coloured close in when the drops are even; ice cloud gives a wide halo and side suns; thicker cloud leaves a blurred bright patch and then no disc at all. Light the cloud takes out of the direct beam comes back as sky light, brightest near the sun, so shadows fade out as cloud thickens and do not simply darken. Cloud edges in front of the sun are bright, the body dark. Cloud shadows cross land, trees and air with soft edges that widen with height; beams and dark rays come from the same cloud.
- *All together:* a ridge, a tree, a cloud and a moon can cover different parts of one sun at once. Say how the shares are joined and what error that makes.
Extra pictures: sun through an oak crown, forest floor in leaf light at noon and in a partial eclipse, sun behind thin cloud, halo in ice cloud, a cumulus edge crossing the sun; a clip of a swaying crown in front of the sun without sparkle or popping.

**What exists.** `planet-air/src/air.rs` and `one-world/world/src/march.rs` already ask for starlight at each ground point and each step through the air: passage through the air by height and star elevation, bent rays, the width of the star's disc, mountains covering part of it, and cloud. They hold ONE star (`Scene.s`). Moons and rings covering the star are only in the offline sheets.

**What others do.** Unreal (its documentation, READ): one value for the whole world by default, per pixel as an option meant for views from space; at most two suns, and the second gets no multiple scattering. Bruneton (functions.glsl, READ in part): passage to the sun from a table, times a smooth step for the share of the disc above the horizon. "Physically Based Real-Time Rendering of Eclipses", Schneegans and others 2025 (search summary only): star with limb darkening, bent light into the shadow, a table made in advance. Read it in full if the network allows.

**Build**
1. *A list of light sources*, short and sorted by brightness at the planet: direction and distance in the camera's frame, angular radius, spectrum, limb darkening, shape if stretched. Stars, bright moons, a companion giant planet, an accretion disc and a nearby nebula use the same record. No fixed limit of two; no branch for "one star".
2. *One function*, `light_at(point, source, band)` = irradiance x passage through the air x share of the disc seen. The share is a product of causes: ground horizon, mountains, cloud, rings, and other bodies (moons, planets, the companion star). Use the closed form for two overlapping discs, with limb darkening; say what error the product makes when two covers overlap each other, and handle that case when both are large.
3. *Everything asks it:* ground, sea, leaves, snow, each step in air, fog and cloud, rings, moons, other planets. So sunset light, long shadows in haze, eclipse shadows crossing cloud, blood-red moons and ring shadows come out of one rule.
4. *Scattering tables are per unit of starlight at each wavelength*, so all stars share one set, read once per star at that star's height. Never blend the stars into one average sun. The star's own width matters again when it is very near its planet: test a disc several degrees wide.
5. *Many shadows, honest cost.* Each extra star costs one more table read and one more cover test per point. Rank by light at the point; a star below a small share of the total keeps its light but may share a coarser shadow, fading over smoothly, never dropped. Give counts for 1, 2, 3 and 6 stars.
6. *Orbits.* Close pair with the planet round both, wide pair with the planet round one, triples and more as nested pairs. Closed-form orbits at time t. Only stable layouts: read Holman and Wiegert 1999 for pairs and a published rule for triples. The stars eclipse each other; the light drops by the right amount and changes colour.
7. *Climate reads the same list:* light by latitude, season and hour from all stars, so weather, ice, plants and rock history follow. A second star may leave places with no true night.
8. *Every band:* a faint red companion can lead in the infrared, a white dwarf in the ultraviolet. Rank per band.

**Pictures, 1600 px or more:** a sunset series in minutes from full sun to dark, with the disc cut by a ridge and by the sea; a total eclipse from the ground, from orbit with the shadow on cloud, and from the moon; Saturn's ring shadow on its clouds and the planet's on the rings; two suns of different colour setting one after the other, with two shadows in two colours; a triple with a far bright star at night; close pair eclipsing each other; each once in near infrared.

**Tests:** total light equals the sum of single-star frames; swapping the order of stars changes nothing; two identical stars at one place equal one of twice the light; the share of the disc has no jump at first and last contact; no light on the night side beyond what the air bends and scatters.

## The plan for the live renderer (23 December)

`photoreal/docs/planet-architecture.md` on this branch is the plan for turning all planet work into one system: parts and who owns what, data contracts, light, bands, the octree, budgets, tests and build order. Read the sections on your part before you design an interface. Hand over in its forms: shares of substances, not colours; one light list; one water module; one ground state; one noise. If your work shows the plan is wrong, say so in your document with the reason, and the plan will be changed. Look comes first in the pictures; the plan decides how the pieces join.

## From a pebble to space, and fast flight

The owner: "you should be able to fly around the planets quickly, and go from like a pebble into space seamlessly."

- One unbroken move from a pebble at the eye, to standing height, to the hills, the coast, the clouds, the whole globe, its moons and the stars, and back down to the same pebble. No loading, cut, fade, pop, or change of place, shape, colour or total light. The pebble, the field it lies in and the brown patch seen from orbit are one thing.
- Fast flight anywhere: low along a valley, round the globe in under a minute, a steep dive from orbit. The natural speed follows the height above the ground, so one control works from walking to orbit; the user can go faster or slower.
- Detail follows size on screen only. There is always a coarser answer already in memory under every place, for ground, water, plants, clouds and air, so a page that is late is a little soft and never a hole. Pages ahead on the path are asked for early, coarse ones first, with a fixed amount of work a frame.
- A finer level must add detail without moving what is already seen. It fades in over a range of size on screen. Two levels of one thing must agree in mean height, slope, colour, roughness and shadow.
- Positions are held against a nearby origin with double offsets. Nothing may shake or swim at pebble scale on the far side of a planet, or while the planet turns and orbits.
- Show it: every job gives at least one clip through its own part of this move, up and down, and one at speed. Check it frame by frame for jumps. Give the pages asked for each frame, the latest a page arrived, and the memory held.

## Ground light and materials (23 December)

The owner, on our cliffs and rocks: "The rocks and faces look kind of flat and like a bit cartoonish and unnatural. Are we lacking like ambient occlusion ... bump maps or roughness and like, you know, physically based rendering? ... the giant causeway sort of stuff, the sides of the rocks, like the pillars, they're just like these stretching textures ... sometimes the rocks look a bit too like artificial with like these like stripes, like really like weird lines." And: "we should support reflections as well and like different types of surfaces ... specular and matte surfaces or like rough surfaces", "we can probably get away with like ray marching or ray tracing the lighting ... mixing in conventional techniques as well ... kind of like what video games do ... looking as best as possible. And also being optimized."

`cloud/rock-look` owns the shared parts below. Others use them, and do not write a second copy.

**One material record for every surface.** Shares of substances (so every band works), roughness, reflectance facing the surface (metals have a spectrum), relief at each size, wetness, coat, and how far light travels inside. Dry dust, polished rock, wet rock, ice, water, leaf and metal are values of this record, not separate shaders. Made by rule, never from a photo texture.

**One reflection law.** A rough matte part that keeps its energy, plus a gloss part that keeps its energy, sharing the light between them. A white rough surface in even white light must vanish into it. Relief too small to draw becomes roughness, so a cliff keeps its tone and shine as the camera moves away.

**Light that reaches a point:**
1. Each sun: share of the disc seen, with shadows from the terrain and a short contact trace near the point, so cracks, ledges and pebbles cast shadows.
2. The sky: which directions are open, not one openness number. An overhang sees the ground and not the sky; a north wall is blue and a wall facing sunlit sand is warm.
3. Light bounced off nearby ground, in its own colour, on by default. One constant "surroundings" colour is not allowed in a finished picture.
4. Small occlusion in cracks and between grains, from the same relief that gives the bumps. It dims only sky and bounced light, never direct sun, and allows for light bouncing inside a pale crack. Gloss gets its own occlusion.
5. Light passing into ice, snow, leaves, salt and thin edges.

**How to make it fast.** Trace a picture with many rays as the truth, then find the cheapest mix whose difference cannot be seen. The expected mix: march the stored terrain for what is large, a small cache of light in the world for bounced light and for what is off screen, a screen-space step for contact detail, and closed forms below that. Each source of light is counted once: say which sizes each method covers. Portable WebGPU compute only; no ray tracing hardware may be required, though it may be used later behind the same call.

**Reflections: one call with a chain of answers.** Trace on screen first; where that has no answer march the stored terrain and water; then the light cache; then the sky with its clouds, suns, moons and rings. Rougher surfaces use a wider, cheaper lookup. Changing from one answer to the next must not show as an edge, and nothing may vanish from a reflection when it leaves the screen.

**Walls.** Never take a wall's pattern from its position in plan: it stretches into vertical streaks. Ask the material in three dimensions, at the point on the rock, in the frame of the bed or joint it belongs to. Real cliffs need real relief: set-back ledges, missing blocks, overhangs and rubble at the foot, and not lines on a smooth sheet. Where a height map cannot hold the shape, use a body with sides.

**No stamped lines.** Beds vary in thickness, hardness and colour, pinch out, are offset by faults and are hidden by rubble, dust and stains. Joints come in sets with a direction, stop at other joints, open and close, and round off with age. If a pattern can be seen to repeat, or to run at one width across a face, it is wrong. Basalt columns have mostly five to seven sides, uneven widths, cross joints at uneven heights, chipped edges, and growth bands across the column, not streaks down it.

**Tests:** the same view in plain grey with light only, in flat light with colour only, and complete. If the grey picture looks flat, the light or the shape is at fault, not the colour. Also a furnace test, a mirror ball and a rough ball in the scene, a wall and a floor of the same rock side by side with the same grain size, and the difference from the many-ray truth.

## Loose cover never stops at a line (23 December)

The owner: "it looks like the rocks don't fully like sort of LOD into the distance ... the rock detail on the terrain has like a hard cutoff ... surely you could do some sort of LOD trickery so then it still looks like the rocks scattered everywhere continue off into the distance and there isn't this sort of hard drop off."

This holds for rocks, pebbles, grass, bushes, trees, coral, foam, ice blocks and anything else that is scattered.

**One field, three forms.** A scatter is a rule over the whole planet: how much ground each size covers at a place, and which pieces those are. What is drawn is chosen by size on screen alone:
1. *A solid*, while a piece is more than a few pixels wide.
2. *A bump on the ground sheet*, from the same place, size, height and tone, down to about a pixel. It still casts its shadow: its height goes into the shadow test, or its shadow is drawn as a smear away from the sun.
3. *A statistic* below that: share of ground covered, mean colour, roughness, and how much shadow the pieces throw on each other and on the ground for this sun and this eye. A rubble plain seen low against the sun is darker than bare soil and brighter with the sun behind the eye; the statistic has to keep that.

`cloud/ground-close` (`src/place.rs`, `src/ladder.rs`) already does this for stones: one lattice per halving of size, one law for the cover. Start from it.

**Rules:**
- No largest distance, no scatter radius, no box of placed pieces. A big boulder is still a solid kilometres away while small stones near the eye are already statistics.
- The far form is on everywhere, on hills and mountains too. The usual fault is a plain full of rubble that ends at the foot of bare, smooth hills. Slope, rock kind and history change the cover; the edge of a patch of detail does not.
- Every piece changes form at its own size on screen, with a small fixed offset for each piece, so no ring or line shows. Forms overlap over a range of sizes, and what one gains the other loses, so cover, brightness and colour do not change.
- At low angles count what is seen, not what lies there: standing pieces hide the ground between them, so far cover looks denser than it does from above.
- Groups are drawn as groups in between: a heap or a clump becomes one low shape before it becomes a statistic.
- Work is bounded by pixels, not by pieces. Say how many solids and bumps are drawn at 3024x1890 at eye height, and show that the number stays about level however far one sees.

**Tests and pictures:** a plain at eye height out to the horizon, with hills behind, sun low in front and sun behind; the same from 100 m and 10 km. Give the mean and the fine contrast of the picture in rows from near to far: neither may step. Compare with a many-ray picture in which every piece is a solid. A clip that flies forward, checked frame by frame for lines that move with the eye.

## Life follows conditions (owner's design, 23 December)

The owner: "add more microbiomes, microclimates and weird niche stuff, and have it all be procedural, so this stuff happens naturally: this grows in these conditions, in this type of rock or this type of environment and light and humidity or weather or climate. So then you just get the biomes, the vegetation, all of that, naturally. Considering geography and geology."

**No place owns a list of plants.** A biome is a name read off afterwards. `planet-climate` already works this way for cover (`cover()` in `life.rs`: shares of trees, shrubs, herbs, moss and bare ground, never a biome). The kinds of plant do not yet: `plant-kinds` still picks them from a table for each place. `cloud/niches` owns the missing link; everyone else asks it.

1. **The place says what it is.** One record at any point and any size: warmth through the year with frost and heat, sunlight reaching the ground through the seasons (slope, aspect, horizon, canopy above), water in soil and air, standing or moving water, rock and what it gives the soil (lime, acid, salt, iron, metals, nutrients), soil depth and grain, wind, snow lying, fire, grazing, spray, warmth from below, time since the ground was last laid bare.
2. **A kind says what it needs.** For each of these a best value, a tolerance and a cost, plus how it grows, spreads and competes. A new kind is one row of numbers; it then turns up wherever it fits, on any world.
3. **Kinds compete.** What fits, reaches the place and stands the shade and the crowd takes its share. Shares go to `cover()` totals, so the two never disagree.
4. **Life changes the place back.** Trees shade and damp the ground, moss holds water, roots hold slopes, litter turns soil acid, dead wood feeds fungi. Two or three passes are enough.
5. **Small climates come from shape.** Cold air pools in hollows, sunny and shaded slopes differ, gorges stay damp, cave mouths are cool and dim, spray zones are wet, stones hold heat, dark rock warms, fog lies under a ridge. Never placed by hand.
6. **At every size.** From a crack in a stone to a continent, by the same rule; the coarse answer is the mean of the fine ones.

## Past the uncanny (owner's verdict, 23 December)

The owner: "keep improving everything to do with planets until it looks photorealistic, right now it's a bit uncanny." This comes before new kinds and new places. A picture that shows something new but fails here is not finished.

The same faults run through nearly all our planet pictures. Check every picture for each, against real photographs of the same subject, light and lens:

1. **Missing middle sizes.** Big shapes and fine grain, nothing between. Real ground has form at every size from the hill to the grain. Measure it: brightness and slope variation by size, beside photographs.
2. **One colour per material.** Real rock, bark, snow and soil shift in hue and value over metres and centimetres, by water, age, dust, wear and life. Variation has a cause and a place, never plain noise.
3. **Too even.** Sizes, gaps, tilts and ages alike; knots in a line, stones like bubbles, leaves all square. Take spreads from published counts, with clumps, gaps and rare big ones.
4. **Things sit on the ground, not in it.** Stones need burial, soil banked against them, contact shadow, litter caught in the lee, wet rims, roots that enter.
5. **Light too flat or too hard.** Shadows are filled by the whole sky and by light bounced from lit ground, with colour. Hollows go dark by distance to their opening. Sun and sky keep their true ratio for that sun height.
6. **Edges and faces without depth.** Steep faces drawn from a height map stretch and drip. Steep rock is real 3D form with broken edges, ledges and overhangs.
7. **Smear and sparks.** Denoising that leaves cloth or paint patterns, and stray white dots. Fix the sampling first; average glints over the pixel; never hide it by blur. State rays per pixel, and show the raw picture beside the finished one.
8. **Everything equally sharp and clean.** Air takes contrast with distance even on clear days. A real lens has a stated focal length, depth of field where it applies, slight glare, a soft shoulder in the highlights. The camera stands where a person would stand.
9. **Far parts from another world.** Trees as lozenges, painted hills, smooth globes. The far form keeps the mean colour, roughness, shadow and speckle of the near one.
10. **Nothing has happened here.** No tracks, falls, stains, drift, broken pieces, dead growth. A place shows its history.

**Test before calling a picture done:** put it in a sheet with five real photographs of the same subject at the same size (photographs linked in your document, never committed). Write which is ours and what gives it away in the first second. Fix that, and look again. Repeat until the give-away needs a long look. Report the last give-away honestly.
