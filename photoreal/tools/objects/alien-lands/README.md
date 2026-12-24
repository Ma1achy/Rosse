# alien-lands

Floating land, great forest, fungus wood, living light and seven worlds of our own. Design, sources, counts and faults: `photoreal/docs/objects/alien-lands.md`. Node 22.18 or later, no packages; Rust for the tracer in `../living-ground/draw`; Python with NumPy and Pillow for the film step.

```
cd ../living-ground/draw && cargo build --release && cd -
node run.ts OUT dawn,below size=1600x900 spp=24     # any view of views.ts and worlds.ts; "all" for every one
node run.ts OUT world-sel band=1                    # near infrared; band=2: temperature
node clip.ts OUT flight frames=96                   # or waking; join frames with ffmpeg
node cost.ts dawn,floor-day err=1,2                 # counts at 3024 x 1890
node --test tests/alien.test.ts
```

Draw at most two scenes at once: each can take 4 GB. Grown trees and rock are kept in `out/`; the folder is only a cache.

| File | Holds |
|---|---|
| `world.ts` | the planet record, the two switches, fitness, living light by wavelength |
| `islands.ts` | the invented lift and all that follows; the solid of one piece; its soil and water |
| `net.ts`, `bake.ts` | skin of a solid; pieces made by all cores and kept |
| `isle.ts` | one piece dressed: rock, forest, hangers, falls, cloud. The error knob |
| `rope.ts`, `hang.ts` | catenary, hanging strand, swing; vines, roots, slung lianas |
| `forest.ts` | the great forest and its floor; night |
| `sow.ts` | setting out plants of `../life-core` and their lamps |
| `herd.ts` | herds, drifting bags, gliders, small fliers |
| `worlds.ts` | seven worlds, each with its cause |
| `views.ts`, `run.ts`, `clip.ts`, `orbit.ts`, `cost.ts` | pictures, clips, the globe, counts |
