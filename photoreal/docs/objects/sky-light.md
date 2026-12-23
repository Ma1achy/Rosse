# Sky light: one light for air, haze, fog and cloud

23 Dec 2026, branch `cloud/sky-light`. Code: `photoreal/tools/objects/sky-light/`. Pictures: `cloud/sky-light-images`. Sources: `light-rendering-review.md`. Shapes are not ours: air and haze from `planet-air`, clouds, fog and weather from `planet-clouds` (its fourth pass), ground from `planet-surfaces`; all are called, none copied or changed.

**Labels** as in `COMMON.md`. Nothing is READ: every paper and picture host refused again. DERIVED: our own test, repeatable with the named command. OURS: a choice.

## 1. In short

1. **A truth.** A tracer that follows light through the whole scene, every scattering. It meets the I3RC step cloud (up .4765, down .3249, lost .1986, against .4767, .3247, .1986 in the MYSTIC report) and Chandrasekhar's exact law, and keeps light to .1 %.
2. **One method for everything.** The star's beam is kept apart and looked up in a small table; all other light lives in a block of cells round the eye, four numbers a cell for each band, carried along 24 directions. Air, haze, fog, cloud, ice, ground and sea pass light to each other through that one record. No fitted constant is left, and no code knows which planet it is on.
@@SHORT
## 2. What was wrong before, and the cause

| Recorded weak point | Cause | Now |
|---|---|---|
| The shaded side of a tower is one flat blue-grey | sky and neighbours were a single number | each cell holds light from its own sky, ground and neighbours |
| Later light in air ignores clouds and mountains | solved for a planet without them | the grid adds the difference that cloud and hills make |
| Fog has a crude depth law | no light solved inside it | the same grid, in flat cells |
| Lightning lights cloud like a lamp | a decay with distance | its light starts in the cells and is carried like any other |
| Shafts computed but hardly seen | even haze, no light between | star depth in the same block, uneven haze, light round the shafts from the grid |
| Cloud light is a fitted slab with two added rules | - | replaced |

## 3. The truth (`truth.rs`)

Light is traced backward from the eye by chance, with null collisions, in spherical air with haze, cloud, ice, fog, ground and sea, phase functions by band. Lightning, which paths from the eye never find inside a storm, is traced forward from the channel and joined to the eye.

**Not free of bias in four ways, all stated:** rays are straight; no polarisation; from the third turn cloud particles turn all bands alike (their g differs by .002); and starlight after the first scattering uses a phase function blurred by 1.2 degrees, or 5 and later 14 when the eye looks more than 35 degrees from the star.

| Test (`cargo test --release`) | Result |
|---|---|
| I3RC case 1, star at 60 degrees, albedo .99 | up .4765, down .3249, lost .1986, each +- .0004; report .47666, .32473, .19861 |
| Isotropic scattering, very deep, albedo .9, three view angles | within .2 % of Chandrasekhar's law, whose H function our solver gives as 2.908 at 1 (known 2.9078) |
| Light kept without absorption, step cloud | to .1 % |
| Clear air, against planet-air's independent solver | 1-2 % at five places in the sky |
| The blur | four views in a cloud of depth 5: 0.1 to 1.7 % (noise of the test 1-3 %) |

The I3RC's own tables could not be opened, so only one of its four step-cloud experiments is checked against numbers from outside, and those came through a search engine's text.

**Two faults the tests found in the truth itself**, both worth knowing. The solver's table of sunlight leaves the haze's forward peak in the beam; the tracer, which scatters that peak itself, counted it twice and was 2 % too bright. And carrying four bands on one path multiplies slightly unlike weights: after some hundred scatterings nearly all light sits in a few huge ones. In a storm this hid the light of a flash almost completely.

## 4. The method (`grid.rs`, `phase.rs`, `look.rs`)

**The beam.** Starlight reaching a point has been bent many times by a little. Its spread by angle after depth t is known exactly in the small-angle limit: each moment falls as exp(-t (1 - chi_l)). So light turned once more toward the eye is one table, S(angle, depth), 256 x 24. Silver linings, coronas, glories and halos are in it, and fade with depth as they should. Its two lowest moments are left to the grid.

**The grid.** The rest of the light is even enough for four numbers: its mean and its flow. The medium is first scaled (a share g^2 of each particle's peak counts as not scattered), then light is carried along 24 directions, plane of cells after plane.
- *Which directions.* (+-.296, +-.296, +-.908) and turns. Two conditions fix them: the averages of the squares are exact, and so is the light through a face in even light.
- *Balance.* A cell gives out exactly what the lines lose in it; its source may lean from side to side, or thick cells would leak.
- *Uneven cells.* The density used is the one that lets as much light through as the uneven one does.
- *Flat cells* work as well as cubes: decks from orbit use cells 4 km wide and .56 km high.
- *Coming to rest.* Coarse blocks give the start; then what a pass still changes is spread by the coarse blocks and added back.
- *Edges.* A block takes light from the next wider one, the widest from planet-air's solution. Only the difference against cloudless air is added to that solution, so there is no seam and nothing changes where there is no cloud.
- *Ground.* Columns know their slope and reflectance; what falls on them comes back next pass. Lamps and lava are light the ground gives off by itself.
- *More than one star, and the moon,* are more beams into the same block. Airglow and starlight come in from outside.

**The eye.** The march looks through the scaled cloud, with the table S less what that already lets through; within 5 degrees of a star it looks through the true cloud, and between 5 and 14 it blends. Both splits are exact; they differ in how much detail by angle they need from the grid.

### An idea that failed
The first grid ran along the 26 lines to a cell's neighbours. Those are the points of Lebedev's 26-point rule, exact to degree 7, and no value ever has to be read between cells. It failed: 8 of the 26 lines are level, so on top of a flat cloud they never leave it and count as a third of the light. The top of a slab came out 25-50 % too bright. The usual 24-direction set was next: 5 % too dark, because it lets 4.6 % too much out of each face. The set above cures both.

### How good scaling can be (`slab1d.py`, `grid_in_a_slab`)
A slab of real drops, no loss, against 40 streams with the full phase function: mean light at .02 to .95 of the depth.

| | Depth 8, star cosine .8 | 30, .8 | 30, .3 |
|---|---|---|---|
| Four numbers a cell at best, share chi_2 | .96-1.06 | .97-1.00 | .99-1.12 |
| the same, share g^2 (**used**) | .98-1.08 | .99-1.02 | .95-1.05 |
| Nine numbers, share chi_3 | .99-1.03 | .995-1.006 | .99-1.03 |
| The grid, cubes | .98-1.13 | .96-1.04 | .96-1.09 |
| The grid, cells 5 times wider than high | .97-1.08 | .96-1.02 | .92-1.09 |

So nine numbers would be the next step if four are not enough; it costs 2.2 times the memory.

## 5. Bake-off
@@BAKE
## 6. Effects, all from the same transport
@@EFFECTS
## 7. Pictures and rounds
@@PICS
## 8. Cost
@@COST
## 9. What we must build
@@BUILD
## 10. What still gives it away
@@AWAY
