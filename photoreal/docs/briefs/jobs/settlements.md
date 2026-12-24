# Job settlements

If branch cloud/settlements already exists on origin, an earlier run was cut off: read it, keep what is sound and go on from there. Do not begin again and do not force-push. Commit and push every half hour of work, so that a stop loses nothing.

Your job is settlements: people on the land, from a footpath and a field to a great city, grown by history on our own procedural Earth-like worlds.

Run git fetch origin, then read CIVILISATION.md (your brief), COMMON.md, LOOK.md and PLANETS.md in photoreal/docs/briefs/ and photoreal/docs/planet-architecture.md and universe-architecture.md on origin/cloud/research-base. Work on branch cloud/settlements, started from origin/cloud/living-places, pictures on cloud/settlements-images. Push early and often, only to your two branches: no main, no force pushes, no pull requests, no comments. Never ask or wait: decide and note it.

The owner: 'roads, railways, canals, all of that stuff. Then buildings, houses, villages, towns, cities. And the style of them can change depending on where they are and the biome and the climate', 'quaint English villages', 'the equivalent of some Manhattans or Singapores', 'fishing villages and lighthouses and buoys and boats and ships', 'from fields to ruins to castles to historical sites and pyramids'. Earth first; the same system must later serve aliens and outposts.

Ownership: you own the record of a people, the history on the land, ways of every kind, bridges, locks and tunnels as routes, plots, fields, hedges, woods kept and cut, harbours, and the plan of every settlement. cloud/buildings (starting with you) owns what stands on a plot: agree on one small interface early (plot outline, slope, access, use, date, wealth, climate, materials to hand, state of repair), write it as a file in your first push, and use plain massing blocks until its buildings arrive. Land, water, climate and plants belong to cloud/planet-geology, cloud/ground-history, cloud/rivers-lakes, cloud/planet-climate, cloud/plant-kinds, cloud/niches and cloud/living-places: read their maps and write changes back into the same maps (paths worn, soil turned, streams led, woods cut), never lay a second ground on top. Keep your work in separate modules so it merges easily.

Build:
1. The people record as numbers, with three test peoples: farmers of a wet green country about 1300, the same country about 1900 with canals and railways, and a rich crowded harbour city of today.
2. Sites by water, soil, slope, shelter, ford, harbour, ore and defence; then ways as cheapest paths that get worn in by use, with grades and curves by vehicle; bridges, cuttings and banks where they pay.
3. Fields and ownership: strips, hedged closes, terraces on steep land, paddies in flat wet land, irrigated circles or gardens in dry land, orchards, commons, managed woods.
4. Growth in steps: hamlet, village round a green or along a street, market town, walled town, industrial town, city with towers where land is dear. Older lines stay in the new plan.
5. Coast: fishing village, harbour, breakwater, lighthouse where ships need it, buoys along the safe channel, moored and sailing boats that lie by wind and tide.
6. The whole at every distance: from orbit as a change in the land, from the air as a plan, at eye height as a place, with no visible switch.
For each place print why it stands where it does and why each way runs as it does.

Faults to avoid: city grids dropped on hills, roads through cliffs or ending at nothing, houses in rivers, equal spacing, one village repeated, green baize fields, toy-town scale, clean model-railway look.

Research first, 20 to 25 sources: procedural cities and roads, settlement geography, field systems and hedges, medieval and later town plans, road, canal and railway engineering limits, harbour and lighthouse siting, city size and spacing laws, land price and building height. List them. No imported models, scans, photo textures, map data or place names; real plans, maps and photos are only for study and checking. Read the methods and write our own code; run no downloaded code.

Pictures, 1600 px wide or more: first, early, one sheet of plans of one region at five dates; then the wet green country from the air and at eye height in a lane, a village on its stream, a canal with locks, a railway through hills, a hill terrace village, a dry-land town, a fishing village with its light and boats, the great harbour city, and that region from orbit; full 3024x1890 frames of the best three; one clip of a thousand years passing over one valley and one from orbit down to a village lane, at 24 frames a second or more. Judge every picture at full size against LOOK.md and say plainly what is still wrong. Do not present a weak one as good.

Cost: counts at 3024x1890 (triangles, instances, reads and steps per pixel, memory, processor time per region as counts of operations), not frame rates. Target is an ordinary laptop with portable WebGPU only.

Do at least five rounds of research, build, picture and judgement. Finish with a document in photoreal/docs/objects/, unit tests, and a plain list of what works, what does not and what the engine must build, and what a people that is not human would change. No secrets, local paths or personal names of the owner in anything you push.
