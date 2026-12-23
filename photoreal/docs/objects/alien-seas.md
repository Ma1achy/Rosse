# Alien seas

Water worlds with imagined life, from sunlit shallows to the dark. Code: `photoreal/tools/objects/planet-ocean/src/alien/` (CPU reference, Rust, no outside crates). Pictures and clips: branch `cloud/alien-seas-images`.

**Labels.** READ (page or paper text) · SUMMARY (only a search summary of the source was seen: the network here opens no paper sites) · COUNTED (by the program) · DERIVED (arithmetic) · PRIOR (memory) · OURS (chosen by eye).

---

## 1. In short

1. **Two numbers of the planet record switch it on**, `imagined_life` and `imagined_land`. Both are off by default. Nothing else asks whether a world is alien.
2. **Life also needs a fit world**: a liquid between its freezing and boiling points, warmth in which chemistry runs, and light or heat from below. A dry or boiling world with the switch on grows nothing.
3. **With both off every place is bit for bit what it was.** Tests, and `same.sh` against the older program.
4. **It extends the job `underwater`.** Water by wavelength, light field, waves, nets, beams, floor march and lamps are theirs. This job adds a layer of living things the same line of sight can meet, shade the same light, and give light back.
5. **Colours come from causes.** A pigment is a band of absorption placed by the star's light left at that depth; tissue colour follows by Kubelka and Munk. No colour is typed in as RGB.
6. **Living light is counted in photons a second** and stored by wavelength. It lights floor, water and bodies near it. It is a billionth of sunlight, and the pictures need a camera to match.
7. **One knob for detail**: the error allowed on screen, in pixels. Shapes are made again for each halving of their size on screen.

## 2. The two switches

| | `imagined_life` | `imagined_land` |
|---|---|---|
| Default | off | off |
| Acts when | on, and `World::habitable()` agrees | on |
| Gives | what `Make::fill` grows from seed, depth, light, ground | `Form::Hoops`; refused with a reason otherwise |
| Seed | the planet's: the same planet always grows the same life | the same |

`World` (`world.rs`) uses the names of `Rec` in `cloud/planet-climate:.../record.rs` (seed, radius, g, stars, day, locked, p0) and adds what a sea needs: solvent, depth, salt, acidity, ice, heat from below, whether high-pressure ice seals the sea from the rock, moons, plankton. **To join:** move the two switches and these fields into `Rec`, or into `BodyRecord` of `planet-architecture.md` 2.6. The job alien-lands had pushed nothing when this was written, so the names are this job's proposal.

`habitable()` gives a reason when it says no: no sea, frozen, boiled away, too hot (above 122 C, the highest growth known, PRIOR), no light and no heat from below. The last one matters for deep ocean planets, where ice under high pressure may cut the water off from the rock [1, 2, 3].

## 3. Worlds

| Name | What it is | Used in |
|---|---|---|
| anadyne | all sea, 5.2 km deep, orange star of 4900 K, two moons, 28 g/kg salt | most pictures |
| murex | no free oxygen; light is taken by purple bacteria | purple sea |
| lidded | small, under 1.9 m of ice where the picture is taken, thicker elsewhere | ice roof |
| natron | warm, pH 10, rich in carbonate: springs of hard water build towers | soda sea |
| gaze | one face to a red dwarf; open sea under it | red-dwarf shallows |

Moons raise tides by `3/2 (m/M) (R/d)^3 R` each. For Earth's Moon this gives .54 m, as it should (tested). For anadyne the two moons give some 10 m and 5 m at equilibrium (DERIVED): slow swells of depth in open sea, with no shore to flood.

Depth zones follow light (share left by wavelength), not a table: which pigments pay, whether leaves pay at all, and when own light is the brightest thing in view.

## 4. What is built

| File | What | Exact or approximate |
|---|---|---|
| `world.rs` | planet numbers, switches, fitness, tides, moons' width and month | tides and orbits exact; fitness a rule of thumb |
| `mesh.rs` | sheets, tubes, lathes, balls made for an error; box tree; copies | exact |
| `life.rs` | tissue, jelly, hits, shadows, openness, sun map, living light | shadows exact near a point, stored farther; stored light within 12 % of the full sum (tested) |
| `grow.rs` | stalks, blades, rafts, roots, baskets, combs, fans, shelves, plumed tubes, tufts, domes, curtains, hangers, a diver for size | shapes OURS |
| `swim.rs` | bells, barrel strings, fin swimmers, walkers, schools, giants, and how each moves | speeds from measured laws, forms OURS |
| `land.rs` | nine sea floors behind the trait `Land` of `dive/floor.rs` | forms OURS, from named causes |
| `brine.rs` | a lake on the floor: mirror, milk, slow waves | mirror exact; milk OURS |
| `globe.rs` | moons, and the planet from orbit laid over `planet-clouds` | moon light checked against the full Moon |
| `seas.rs` | places, what lives where, camera, clips | - |

**Hooks in shared files.** `dive/trace.rs`: `Dive.life`, `Dive.brine`, and calls in `lit` and `water_ray`. `dive/floor.rs`: trait `Land`, field `Place.land`. `dive/scenes.rs`: extra absorbers, milk, moons. `sky.rs`: moons. `planet-water`: the floor of `gamut` went from 1e-12 to 1e-30, because it turned light as dim as living light grey.

### 4.1 Tissue
Reflectance of thick tissue is `R = 1 + x - sqrt(x^2 + 2x)`, with `x` = absorption over scattering, summed over pigment bands. A film lets `0.62 exp(-x d)` through and is lit from both sides, which gives leaves their amber glow against the light.

*Which pigment.* The catcher sits on the short side of the wavelength with most photons left at that depth (`best_light`), with a second in the blue and a third in the red. Plants under other stars are expected to follow the photon peak [4, 5]. It lets the long side pass, so leaves look gold to rust. Under a red dwarf the peak moves to longer waves and little is left to send back. Purple bacteria take 805, 865 and 592 nm, and their carotenoids 505 nm [6]; what they leave is violet and red.

*Jelly* is a skin with a small scattering depth, thicker seen edge-on, so rims are bright and middles clear. Up to 14 films a line of sight.

### 4.2 Living light
`photons()` turns a rate, a peak and a width into light at 1 m by band. Most sea animals peak between 440 and 506 nm [7, 8]; single-cell algae flash 1e9 to 1e11 photons a second [9].

| Source here | Photons a second | Label |
|---|---|---|
| one cell in a wake | up to 8e10 | inside the measured range |
| one lamp of a fin swimmer, at its peak | 2.5e12 | OURS, for an animal of 2.3 m |
| a meadow lamp at the crest of a pulse | about 1e12 to 1e13 | OURS, high: an organ 1 to 8 cm across |

A lamp of 1e12 photons a second gives .3 billionths of sunlight at 1 m (DERIVED), a ten-thousandth of the full Moon's light. **The dark picture is therefore what a low-light camera would record, not what an eye would see**: roughly f/1.4, 1 s, ISO 400 000 (DERIVED, to a factor of two).

It lights its surroundings through a store of cells: sources farther than two cells are summed once a cell, nearer ones one by one, and the share passes smoothly from one to the other.

### 4.3 Movement
- Swimmers: swing .2 of the length, speed `3.3 x swing x beat` for large ones and `Re = .03 Sw^(4/3)` for small ones [10, 11]; Strouhal number near .3 (tested).
- Fins that carry waves: wavelength about 20 times the mean swing [12]; number of waves follows from fin height.
- Bells: squeeze, slow opening, rest. Flat bells row, tall ones jet [13]; the pause is where they gain way without effort [14].
- Walkers: neighbouring legs half a step apart, each foot down for two thirds of the round (PRIOR).
- Schools and wakes are closed forms of time, so any frame can be asked for alone.

### 4.4 Depth and scale
A black thing is lost to sight at about 4.8 over the beam loss [15]: 40 to 70 m in the clear water here. The giant is placed inside that distance and against the light, a diver between. Fog and outlines do this work in games and films too [16, 17].

## 5. Zones

| Zone | Light | What lives there, and why there |
|---|---|---|
| Bright shallows | nets of sunlight | domes and baskets on rock, tufts on sand, small swimmers |
| Stalk forest | gold through leaves | stalks from rock to surface, held up by gas; far more leaf near the top, where the light is |
| Rafts | beams between mats | mats with roots that hang into the blue; bells and schools in the shade |
| Twilight slope | blue from above only | sifters that face the current; red hides, black at that depth |
| Cave garden | one hole in the roof | leaves only under the hole; shelves, fans and hanging roots elsewhere, on walls and ceiling |
| Brine lake | lamps | shells along the shore, plumed tubes behind, by height above the brine |
| Vent city | lamps | tubes round running springs, by distance to one |
| Open dark | their own | meadow of lamps, swimmers with rows of lights, wakes |
| Ice roof | through ice and cracks | curtains and hangers rooted in the ice, walkers on the ceiling |
| Soda sea | green, soft | towers of carbonate with turf and domes |
