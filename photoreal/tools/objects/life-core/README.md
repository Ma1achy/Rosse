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

## Animals of the sea (`sea.ts`, added by alien-seas-2)

```sh
node sea.ts '{"seed":4417,"light":0.6,"best":480,"see":45,"depth":4,"clear":2,"bar":1.7,"T":21,"oxygen":0.95,"lime":1,"grown":0.5,"spring":0,"shelter":0.6,"roof":0}' table
```

- `Sea` is the place as numbers: light left and its best wavelength, sight, depth, pressure, warmth, oxygen, lime, food made above and by springs, shelter, ice roof. No list of kinds belongs to a place.
- `BeastPlan.sea` holds what a body in water has besides: drive, fins, paddles, arms, jelly, bell, colony, pigment bands. The rest of the record (girth, eyes, plates, lamps, coat) is the one used on land.
- `WATER` holds the laws, beside `LAWS`. `suit` asks them of a plan, as `limits` does on land. `seaKin` calls `kin` and lets the water part slide with it.
- `web` lets kin of the founders at many sizes compete for the food there is, and returns who is present, how many a square metre, in what groups, and who eats whom.
- The printed lines are read by `planet-ocean/src/alien/plan.rs`, which grows the body (flesh from the crate `animals`).
