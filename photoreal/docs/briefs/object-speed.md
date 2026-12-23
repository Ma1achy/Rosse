# object-speed: stars, discs, jets, remnants and nebulae that run at 60 fps

Read `COMMON.md` and `LOOK.md`, then the documents and code on `cloud/stars-look`, `stars-close`, `compact-look`, `compact-look-2`, `jets-nuclei`, `jets-2`, `discs-systems`, `planet-discs-2`, `remnants`, `planetary`, `variety`, `pillars`, `lensing-system` and `metrics`, whichever have pushed. Fetch again every few hours: they are still being improved. They own the looks; you own how it runs on the GPU. Planets belong to `planet-speed`.

Known costs: a lit feeding disc needs about 26,000 operations a pixel at its cheapest, too heavy; a pulsar wind takes 130 steps of up to 25 noises.

1. **Research first.** Published costs for real-time volumes, black holes, fire, clouds and sparse grids; stored noise and flow maps, distance bounds for empty space, equal-angle and matched steps, cheap shadowing (deep maps, cones, light stored in a coarse grid), temporal reuse that does not smear a turning disc, impostors for small sizes.
2. **Budget.** A table of each object at four sizes (point, 30 px, 300 px, full view): cost now, target, plan. Full view must fit about 8 ms on a laptop GPU of about 4 teraflops, which at 3024x1890 is a few thousand operations a pixel; work out the exact number and use it. Also the case of hundreds of small objects at once.
3. **Build one shared path.** One set of WGSL functions for all of these, because they are all volumes with a density, a light and a flow: bounds, empty-space skip, step rule, stored detail that follows the flow, light, and the join into the engine's one march and one lensing system. No fork, no second octree. An object is a record with parameters.
4. **Prove it on three first:** a feeding disc, a jet and a remnant. Then the rest.
5. **Check it.** Software WebGPU as `COMMON.md` says: against the CPU reference, full size and contrast raised 30 times, still and turning, with counts. Software timings are not GPU timings: never quote them as frame times. Leave a one-command timing page for real hardware.
6. Handing over between sizes: same total light at every size, no pop.

Branch `cloud/object-speed`, pictures on `cloud/object-speed-images`, document `photoreal/docs/objects/object-speed.md`.
