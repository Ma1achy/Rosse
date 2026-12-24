# life-core

One record for living things, plants and animals, and what grows from it. Shared by all jobs that make life; `alien-lands` made it first. No packages, Node 22.18 or later. `node --test tests/life.test.ts`.

```ts
const home = { seed, g, air, T, wet, wind, star, light };        // the world: pull and air over Earth's, C, K, light over full sun
const [line] = founders(home, 'beast', 4);                       // founding plans of this world
const cousin = kin(line, 3, 0.45);                               // 1 a family, .45 a species, .12 another of the same kind
const { g, notes } = limits(cousin, home);                       // legs, stems, wings and bags as this world asks
score(g, home).ok                                                // stands, feeds, does not cut itself, reads as an outline
build(scene, g, pose(g, home, t), hide(scene, g, null), g.size / 100)   // triangles at t seconds of its walk
grow(plantGenome, materials(scene, plantGenome, star, null), level)     // a plant; level -1 very near .. 2 far
```

## The record (`genome.ts`)

| Part | Numbers |
|---|---|
| `Genome` | id, line, seed, kind, size in m, `plant` or `beast`, `from` (its parent) |
| `PlantPlan` | up to three orders of `axes` (length, width, taper, bend toward light, wander, coil, number and angle of branches), one `organ`, stems, pigments, flesh, lamps |
| `Organ` | one sheet that sweeps round its stem. `wrap` 0 is a blade, 1 a full ring; `lift` and `turn` make it a cup or a cap; ruffle, lobes, splits, ribs, gills |
| `BeastPlan` | girth along the body, depth, arch, pitch, `limbs`, neck, head, eyes, crest, feelers, tail, gas bag, trailing threads, plates, three pigments, coat pattern, lamps |
| `Limb` | place, joints, length, splay, bend, `web` (a wing), foot, `free` (an arm or feeler) |

**To add a trait:** put a number in the record, draw it in `founders`, let it slide in `kin`, and use it where the body or plant is built. Do not branch on a name.

Water animals: `limits` knows land and air only. The job alien-seas-2 should add buoyancy, stroke and drag there, beside `leg`, `wing` and `bag` in `LAWS`.

`face` (with the light given to `grow`) turns leaves and the plane of the branches square to a light that hardly moves; `folded(g, f)` draws a plant up along its stem without changing a length. Both came from `wild-worlds`; plans without them grow as before.
