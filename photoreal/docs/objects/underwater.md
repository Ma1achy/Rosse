# Under water

Code: `photoreal/tools/objects/planet-ocean/src/dive/` (Rust, no outside crates). Pictures and clips: branch `cloud/underwater-images`. This replaces the view from below in `under.rs`, which now only serves the sea bed as seen from above by the older sea views.

Labels: READ (the text or the data itself), TABLE (numbers read in an open transcription, not in the paper), SEARCH (search summary only), PRIOR (memory), DERIVED, OURS (a choice), COUNTED (by the program).

**What could not be opened.** This machine may not reach journals, university pages or photo sites. No paper was read in full in this job and **no photograph could be opened**. Pictures were judged against measured facts and against the owner's six points, not beside photographs. The next pass should start there.

## 1. How it works

1. **Water is a list of properties by wavelength**: absorption, scattering by molecules, scattering by particles. Pigment, silt, brown matter and chalk are amounts. Eight bands cover the chosen range; screen colour is made in the last step.
2. **Light turned many times** is solved once for a scene: 26 level layers, 384 directions, 8 bands, order after order until it changes by under 0.02 %. It gives the colour of open water in every direction, the light on every side of a stone, and the light a pale floor throws back.
3. **Sunlight turned once** is traced, so it has beams and shadows. The surface of the moment bends the sun's rays; the bundles are dropped on the real floor, reef included. Their crowding is the net of light. The same rays dropped on 14 to 17 level sheets are the beams.
4. **Light turned by less than 7 degrees** (71 % of particle scattering) is not lost: it is kept apart and spread over the picture afterwards. That is the soft glow round the sun and round every bright thing.
5. **The surface is one object** for above and below: the wave tiles of `ocean-2`, laid out each moment on five nested maps.
6. **The floor is a solid in space.** Rock is a distance field on three nested grids with ledges, undercuts, holes and arches. Finer relief is added at the point in space, so a steep side is never stretched. Sand is a height with ripples, mounds, tracks and grains. Loose pieces lie part buried.
7. **One path for the eye** in air, through the surface from either side, and in water. The dive clip uses it without a cut.

## 2. Measured numbers used

| What | Value | Source |
|---|---|---|
| Absorption of pure water, 300 to 390 nm; 410 to 720 nm | table every 10 nm | Mason 2016; Pope and Fry 1997, TABLE. They disagree at 400 nm (.0022, .0066 1/m); joined at the middle, OURS |
| Same, 725 to 950 nm | eight points | PRIOR, needs a table |
| Turning of light by angle | Catalina Channel, 530 nm: 26 % within half a degree, 62 % within 5, 75 % within 10, 1.3 % backward | Petzold 1972, TABLE |
| Pigment | A chl^(1-B), 400 to 700 nm | Bricaud 1995, TABLE |
| Check of the mixtures | absorption of types I to IB and 1C to 3C | Solonenko and Mobley 2015, TABLE; test `water_types_are_in_the_measured_range` |
| Check of the light field | falls by .016 to .045 per m at 450 nm in clear water; measured .022 to .034 | same; test `light_falls_off_near_the_measured_rate` |
| Window overhead | 97 degrees wide in still water, up to 122 with waves | Lynch 2015, SEARCH; follows here from refraction alone |
| Net strength | peaks over 7 times the mean down to 3 m in light wind; best lenses in 1 to 5 m/s | Hieronymi and Macke 2012, RaDyO, SEARCH |
| Ripples | orbital ripples .62 of the swing; grain-bound 535 grains; steepness law; limits at 20 and 100 | Wiberg and Harris 1994, PRIOR for constants, SEARCH for method |
| Spur and groove | spurs .5 to 10 m high, 5 to 150 m apart, grooves 1 to 100 m wide | SEARCH |
| Pillow lava | commonly up to 1 m across | SEARCH |
| Chimneys | over 10 m possible; anhydrite wall first, then sulphide | WHOI and others, SEARCH |
| Nodules | mm to cm, over 50 % cover in the richest areas, sunk in the mud | SEARCH |
| Floating flakes | number over size falls with the cube, near the surface | SEARCH |
| Living light | mean peak 483 nm, some 75 nm wide | Widder 1983, SEARCH |
| Under Antarctic pack ice in spring | under .1 % of daylight | SEARCH; the picture uses 5 % (thin summer ice), OURS |

**What we learnt about light nets.** The first nets were soft because of the wind. Waves of a few centimetres turn the light by about 1.5 degrees; over 3.6 m that is a 10 cm smear. Thin lines need a calm surface with waves from half a metre to a few metres left over from an earlier breeze. The size of the sun then sets the limit: lines cannot be thinner than about 7 mm per metre of depth. (DERIVED; agrees with the measured wind range above.)

