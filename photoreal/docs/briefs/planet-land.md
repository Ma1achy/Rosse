# planet-land: carved land, scattered detail, real waves and craters

Read `PLANETS.md`. Branch from `origin/cloud/planet-surfaces`. That job may still be running: do not push to its branch.

**Faults to fix.** The hills are the same crumpled bump everywhere, with no valleys, rivers or slopes worn by water; plants are flat green paint; Mars rocks look low-polygon, with stepped bases; its sand is too yellow and smooth; white specks sit on the horizon; Earth coasts have hooks and straight cuts.

**1. Erosion.** This matters most. Run it properly on the CPU at map scale (uplift, stream power, sediment, hillslope diffusion, glaciers), then carry it down to fine detail that follows the same rivers and ridges: drainage networks that agree across cells, erosion noise with derivatives, stored patches. Compare the ways and choose. Rivers run downhill to a sea or basin, join, meander, make floodplains, deltas and fans; ridges are sharp or rounded by climate and age; glaciers carve bowls and U-shaped valleys; wind makes yardangs and all dune types; coasts have beaches, cliffs, bays and shelves. Check drainage density, Hack's law, slope against area, and hypsometry.
**2. Scattered detail.** Rocks, boulders, pebbles, cobbles, gravel, scree below cliffs, crust plates, ripples, ice blocks, fallen ejecta. Plants belong to `planet-plants`; give it soil depth, wetness and slope. Placed by cause and by cell with measured size counts, from metres to millimetres; shapes varied and worn, half buried, with dust and shadow; drawn as geometry near, then as statistics of colour, roughness and shadow far away, with no pop.
**3. Craters.** Simple, complex, central peak, peak ring, multi-ring basins, rays, ejecta blankets, secondary chains, terraces, melt pools, overlap in age order, wear with age, pedestal and rampart types on Mars, palimpsests on ice. Counts and depth against diameter from measurements.
**4. Coasts and sea bed.** Shelves, beaches, cliffs, bars and depth maps for `planet-ocean`, which owns the water, the waves and the shared wind field. Use its wind for dunes and dust.
**5. Close ground.** Soil, sand, dust, snow, ice and lava surfaces that hold up at standing height, with measured reflectance.

**Pictures:** river country and a mountain range from 10 km and from the ground; a delta from orbit; a desert with dunes; a glacier valley; Moon-like highland and mare at low sun; Mars again beside the first version; an icy moon with ridges; a lava field.

**Detail and levels.** The owner wants the ground really detailed and fast. Plan the levels of detail first: one continuous scheme from orbit to millimetres, error measured in pixels, height, colour, roughness and shadow conserved between levels, no cracks, pops or shimmer. Report triangles or steps, memory, pages and streaming rate during a fast descent, with a speed-against-error curve.
