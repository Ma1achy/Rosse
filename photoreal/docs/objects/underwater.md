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

## 3. The floor, by cause

A place is numbers: depth, waves over it, grain, gravity, temperature, kind of rock. `Kind` chooses which builders act; it is still a list of names, which the planet plan wants gone (see 8).

| Floor | What makes its shape here |
|---|---|
| Lagoon, bank | sand moved by the swell: ripples of a length and height that follow from height and period of the waves, depth and grain; none where the water is too slow or too fast. Reef heads with narrow feet, ledges, holes, arches |
| Spurs and grooves | tongues of reef running seaward, sand channels between |
| Wall | a face with bays, shelves and caves, a lip at the top |
| Boulders, shelf, river bed | bodies cut by planes, then worn; five sizes of loose pieces on top |
| Mud, deep plain | mounds with a hole at the top, trails |
| Pillow lava | sacks lying down the slope, in four sizes, ribbed where the skin was stretched |
| Vents | mound, spires with ribs, buds and flanges, open pipes; smoke that widens by about .12 of its height and bends with the current |
| Nodules | dark potatoes sunk in pale clay, in patches |
| Under ice | an uneven underside, broken slabs pushed down along ridges, cracks that leak light, brown algae in patches |
| Ice moon | the same vents on dark rock under 30 km of water and weak gravity (.113 m/s2); clear water with a little silica dust. Theoretical |
| Breaking wave overhead | a rolling cloud of air, thick at the front, sinking and thinning behind it; it turns all colours alike, and shades itself |
| Methane lake | rounded ice stones in dark organic sludge, orange light. Water optics here are PRIOR: no visible-light data for the liquid was found |

**For living things.** `Floor::site(x, y, z, light)` looks down from height z and answers: depth, normal, slope, rock or sand, grain, light by band, speed and width of the water's swing, temperature. Give it `Dive::daylight` for the light. Under ledges it is asked from below the ledge, so every storey has its own answer. `planet-ocean dive NAME --spots N --csv FILE` writes many such places at once.

**Corals.** `plant-reef.ts` hands those places to the kinds of `cloud/reef-life` (commit e438bf60); each kind settles by that job's own liking for light, movement and slope, in clumps of a metre or two. `life.rs` reads the scene file and traces it with this water, these nets and these shadows. The pictures named `*-reef` are made so. That code is not copied here: the script needs a checkout of the other branch (`REEF=`).

## 4. Bands

Nothing is stored as a colour. `--band nir` (700 to 900 nm) and `--band uv` (300 to 400 nm) redo only the light; shape, waves and nets stay. Seen in `bands.png` (300 to 400 nm above, visible in the middle, 700 to 900 nm below): in ultraviolet the water is pale with its own scattered light, sand and nets still show, corals are dark; in near infrared light is gone within a few metres, only the shortest part of the band is left, and the near flakes outshine the reef. Screen mapping: the long third of the band is red, the middle green, the short blue. **Thermal infrared:** water is opaque within a tenth of a millimetre, so a picture there is one even glow at the temperature of the water touching the lens; no picture is drawn. **Radio:** the same within millimetres to centimetres in salt water. **Missing:** reflectance outside 350 to 900 nm; the curves in `matter.rs` are PRIOR in shape and level.

## 5. Cost at 3024 x 1890, as counts

5.72 million pixels, one sample a pixel. COUNTED in the lagoon view (reference setting); other views in brackets.

| Work | For each pixel | For the frame |
|---|---|---|
| Rays through water (eye, and mirrored at the surface) | 1.29 (1.0 to 1.4) | 7.4 M |
| Steps along the floor's distance field | 53 (17 to 60) | 300 M |
| Light steps in the water, each one read of the beam sheets, one of the sun's depth | 43 | 246 M |
| Looks at the surface, map reads | 11 to 13, 13 to 16 | 85 M. Summing the wave tiles directly took 25 looks and 920 reads |
| At a floor point (DERIVED from the code) | 5 distances for the normal, 6 openness rays of up to 40 coarse steps, up to 9 contact steps, 2 to 4 net reads | |

| Made once a moment | Count |
|---|---|
| Surface maps | 5 maps, 3.0 M places |
| Net on the floor | 37.7 M rays near, 16.8 M far, 3 or 2 depth reads each |
| Beam sheets | 26 M rays on 16 sheets |
| **Made once a place** | |
| Light field | 26 x 384 x 384 x 8 products an order, 15 to 40 orders |
| Rock grids | 34 M distances kept (138 MB as 32-bit; 8-bit is enough for a graphics card) |

This is the truth to check a fast version against, not the fast version. What a WGSL version should change, in order of gain: (1) steps along the floor: start each ray from a coarse depth of the tile and use the last frame, 53 to about 12; (2) light steps: a froxel volume of 160 x 100 x 64, about 1 M cells a frame, instead of 246 M steps; (3) nets by drawing a grid of 512 x 512 surface triangles onto the floor instead of 54 M points; (4) openness from the stored grids in 2 rays with reuse. All DERIVED, none tried. A ray costs the same however far it sees, because relief, stones and waves stop at the size of a pixel; the one knob for this is the width of a pixel handed down with every ray.

## 6. How others draw it, and sources

What the drawing sources gave (all SEARCH, none opened):

- *Film:* the second Avatar film simulated bubbles as a true two-phase flow and let one physical renderer handle nets, beams, many turnings of light and wet gloss together. Taken: one light for all of them, no added effects.
- *Real-time spectral water* (Monzon and others 2024): measured loss of daylight with depth per water type, fitted to a closed form, about 60 frames a second. Taken: wavelength matters more than anything else for colour; our solved layers are the truth such a fit can be checked against.
- *Nets in real time* (Wallace 2011; Yang and Ouyang 2021; Gruen 2019): move a grid of surface points along the bent rays and compare old and new areas. Taken: the idea, with points dropped on the true floor. Known fault of all grid methods: creases blur when the grid is coarse.
- *Image formation* (Akkaynak and Treibitz 2018): light from an object and light added by the water fade at different rates. Taken: the straight, the slightly turned and the added light are kept apart.
- *Ripple lines* (Tricard and others 2019, phasor noise): the phase of a narrow band of waves gives stripes with natural forks. Taken: the idea, made here with our own Fourier code; real wave ripples show the same forks after a change of weather (Perron and Myrow 2018).

| # | Source | Used for |
|---|---|---|
| 1 | Pope and Fry 1997, table in [jerlov 1.45](https://pypi.org/project/jerlov/) | absorption of water |
| 2 | Mason, Cone and Fry 2016, same package | ultraviolet absorption |
| 3 | Petzold 1972, same package | scattering by angle |
| 4 | Bricaud and others 1995, same package | pigment |
| 5 | [Solonenko and Mobley 2015](https://dx.doi.org/10.1364/ao.54.005392), table in the same package | water types, checks |
| 6 | [Mobley, Sundman and Boss 2002](https://dx.doi.org/10.1364/AO.41.001035) | the exact shape of backward scattering matters little if its share is right |
| 7 | [Akkaynak and Treibitz 2018](https://openaccess.thecvf.com/content_cvpr_2018/papers/Akkaynak_A_Revised_Underwater_CVPR_2018_paper.pdf) | image formation |
| 8 | [Monzon and others 2024](https://graphics.unizar.es/projects/EG24Underwater/) | real-time spectral water |
| 9 | [Premoze and Ashikhmin 2001](https://diglib.eg.org/handle/10.2312/8659) | natural waters offline |
| 10 | [Hieronymi and Macke 2012](https://os.copernicus.org/articles/8/103/2012/os-8-103-2012.pdf) | flashes, which waves focus where |
| 11 | [RaDyO report, Stramski](https://apps.dtic.mil/sti/pdfs/ADA556817.pdf) | net strength against wind |
| 12 | [Yang and Ouyang, Ray Tracing Gems II, ch. 30](https://developer.download.nvidia.com/ray-tracing-gems/rtg2-chapter30-preprint.pdf) | nets in games |
| 13 | [Gruen, Ray Tracing Gems, ch. 14](https://rd.springer.com/content/pdf/10.1007/978-1-4842-4427-2_14.pdf) | nets and beams together |
| 14 | [Wallace, real-time caustics](https://medium.com/@evanwallace/rendering-realtime-caustics-in-webgl-2a99a29a0b2c) | area ratio |
| 15 | [Water technology of Avatar 2](https://unity.com/blog/industry/technology-behind-avatar-the-way-of-water) | film practice |
| 16 | [Snell's window and roughness](https://mdpi.com/2077-1312/7/3/70); [Lynch 2015 in Optica Spotlight](https://opg.optica.org/spotlight/summary.cfm?id=301426) | width of the bright window |
| 17 | [Wiberg and Harris 1994](https://earthref.org/ERR/49348) | ripples |
| 18 | [Perron, Myrow and others 2018](https://news.mit.edu/2018/beach-sand-ripples-ancient-weather-0928) | forks in ripples |
| 19 | [Tricard and others 2019](https://www.doi.org/10.1145/3306346.3322990) | stripes from phase |
| 20 | [Duce and others 2016](https://researchonline.jcu.edu.au/43935/); [spur and groove, Wikipedia](https://en.wikipedia.org/wiki/Spur_and_groove_formation) | reef front |
| 21 | [How to build a black smoker chimney, WHOI](https://www.whoi.edu/oceanus/feature/how-to-build-a-black-smoker-chimney) | chimneys |
| 22 | [Walker 1992, pillow sizes](https://link.springer.com/content/pdf/10.1007%2FBF00301392.pdf) | pillow lava |
| 23 | [Nodules, Biogeosciences 2018](https://bg.copernicus.org/articles/15/2525/2018/bg-15-2525-2018.html) | nodule fields |
| 24 | [Global particle sizes, UVP5](https://essd.copernicus.org/articles/14/4315/2022/essd-14-4315-2022-metrics.html) | floating flakes |
| 25 | [Ocean Optics Web Book, bioluminescence](https://oceanopticsbook.info/view/light-and-radiometry/level-2/bioluminescence) | living light |
| 26 | [Arndt and others 2017](https://epic2-clone.awi.de/44409/1/jgrc22171.pdf) | light under pack ice |
| 27 | [Hsu and others 2015](https://www.doi.org/10.1038/NATURE14262) | silica dust in an ice moon's sea |
| 28 | [Mastrogiuseppe and others 2014](https://ui.adsabs.harvard.edu/abs/2014GeoRL..41.1432M/abstract) | methane sea, depth and sludge |

**Downloads to ask for:** papers 8, 10, 17 and 20 in full; reflectance spectra of carbonate sand, turf algae and coralline crust; water absorption 725 to 1000 nm; a set of dive photographs to compare with.

## 7. Rounds

Each round: draw, look at size, write the worst faults, fix the cause.

| Round | Worst faults seen | Cause and cure |
|---|---|---|
| 0 | the six in the brief | - |
| 1 | black lamps, white wall picture, floating reef, phantom columns, blurred nets | lamp direction reversed; balance divided by no red; distance to sparse stones too large |
| 2 | nets still soft; black patches far down; popcorn rubble | wind ripples smear the focus (section 2); numbers lose millimetres at 2200 m, so deep places keep a near frame; rubble made of sticks and flat bits |
| 3 | purple sky, flat-topped lava, smoke in grains, shell-like ice | sky colour to spectrum by a power law of wavelength; each lava sack stands on its own spot; each plume stepped where the ray meets it; ice as broken slabs |
| 4 | zebra stripes on rock and sand | the remover of loose pieces shaved the skin of held rock |
| 5 | rows and contour lines on rock, sand like cloth, a line where nets change | lattice turned off the axes; relief between 1 mm and 5 cm added; larger near net |
| 6 | black slits under lamps, stones hovering, outlines | rays stopped 3 to 4 cm inside the rock; stones did not know of the scour round rocks; bumps changed sign from cell to cell. Found with `--probe`, held by the test `a_ray_stops_at_the_skin` |
| 7 | bare reef, empty green water | corals, kelp and small life of `cloud/reef-life` on this floor |
| 8 | sweet-shop mixture, flat coloured discs, straight step in the sand, river as olive soup | kinds clump; sun-cup corals never grown so coarsely that they lose their cups; stored rock made exact within 1.75 m; brown matter instead of silt |

## 8. What still gives each picture away

**All.** No photograph was at hand to compare with. Light that bounces between stones is one mean colour of the floor. Sunlit edges have no colour fringe. Nothing moves in the wash except leaves given a fixed bend.

- **Lagoon, lagoon with corals:** the patches of sky seen in the surface show rings like a contour map; the far reef is plainer than the near one; corals stand on the rock without a dead rim or shade line where they join it; no fish.
- **Reef wall:** the sun is one white disc of glitter without separate sparks; the shaded face has almost no detail; the edge of the bright window is soft and only partly in view.
- **Sunbeams:** beams are a little too even in width; one small piece of reef still hangs free.
- **Waterline:** the water film is a smooth band made by rule, not a bent picture; no drops on the glass; the sky has no cloud, because the stored skies live on another branch.
- **Sand at 1 m:** ripples run too evenly and hardly fork; few shells, no weed scraps. **Sand at 10 cm:** grains are of one family, with no clear shell shards or glassy grains; stones look like clay.
- **Kelp coast:** leaves are too stiff and alike and stand out level; the canopy hardly shades the floor below.
- **River:** one brown for everything; no drifting leaves, no soft silt cloud near the bed.
- **Night:** floating bits are too even in size; the lamp's cone has no visible edge in the water and casts no shadow in it.
- **Vents, ice moon:** spires are lumpy columns, without the thin pipes and overhanging flanges of real ones; smoke widens too straight and lacks rolling edges; colours lie in blots; the whole reads as lit by one flat lamp.
- **Under ice:** slabs too few and too clean; the bright crack swells into a blurred blot near the eye; no brine tubes, ice needles or trapped air.
- **Methane:** ice stones all of one roundness; the liquid's clearness is a guess.
- **Pillow lava, nodules, deep plain:** glassy crust and cracks missing on the lava; nodules evenly scattered; the plain has no whale bones, only the dark plain itself.

- **Breaker from below:** the cloud of air stands where a line says, not where the surface really breaks; it has no trails of rising bubbles; its underside is grainy.

**Not built:** froth driven by the breaking record of `foam.rs`; sea grass on the bank floor and a picture of it; mud as a picture; quality tiers for the cheap version; living light beyond single sparks; more than one sun; swinging weed driven by `site`. The floor still starts from a named kind; the planet plan wants conditions only.

**Clips, frame by frame** (mean change between neighbours, of 255, at 240 x 135): moving light 9 to 13; the dive 6 to 20, highest while the water line rolls up the glass and nowhere a single jump. A first version crossed the surface in one frame (43 against about 15 around it) and was redone. Each clip has one sample a pixel, so fine glitter shimmers a little.

## 9. Tests

`cargo test --release dive` (25 tests, about a minute). They hold: scattering adds up to one; water types against the measured table; daylight falls at the measured rate; no light is made without a source; nets keep the light and still water draws none; the maps are the same surface as the wave sum; a line meets the water from both sides; ripples follow the swing and vanish in still or deep water; rock overhangs; rays stop at the skin; the way through the surface has no jump; the window is 97 degrees wide; red light goes first at a site; the same numbers give the same picture; the search tree for corals finds what a full search finds; froth needs a breaking wave and stays near the surface.
