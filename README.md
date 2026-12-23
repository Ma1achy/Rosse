# Pictures of the nebula census

Text: `photoreal/docs/objects/nebula-census.md` on `cloud/nebula-census`. Made by `photoreal/tools/objects/nebula-census/`.

**Curves.** One page per galaxy: green `octree-base`, orange `variety` (both before), blue the census; bands are the spread between seeds; black is measured. Measured slopes are drawn as lines whose height is set to ours, because catalogues could not be opened here.
- `curves-<galaxy>.png`: brightness, sizes, brightness and density with size, height, remnants.
- `curves-all.png`: twelve galaxies against star formation. `curves-place.png`: clouds, clustering, arms, metals.

**Pictures** from a CPU marcher (`render.cpp`), not from the renderer itself. Linear light, glare, film curve; no survey stretch. "Lines": sulphur red, hydrogen green, oxygen blue. "Visible": starlight plus the lines in their own colours.
- `lineup.png`: one true scale, from a small region to a giant, a remnant and planetary nebulae beside them; each in its own place in the galaxy. Every panel has its own exposure. Top lines, bottom visible.
- `arm-lines.png`, `arm-visible.png`: 2 kpc of an arm.
- `galaxy-<name>.png`: top face-on, bottom 45 degrees; left lines, right visible. Each panel 1000 px.
- `renderer-region.png`: the renderer itself (software WebGPU, 320 px, not fully settled), looking down on about 600 pc of an arm with the census in it.
- `round-1..4.png`: how the pictures changed.

Known faults: whole galaxies in visible light are blotchy (middle-aged stars follow the molecular map); M31 lacks its ring because the renderer's gas does; giants lack loops and pillars.
