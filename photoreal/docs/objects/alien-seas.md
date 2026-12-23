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

`World` (`world.rs`) uses the names of `Rec` in `cloud/planet-climate:.../record.rs` (seed, radius, g, stars, day, locked, p0) and adds what a sea needs: solvent, depth, salt, acidity, ice, heat from below, whether high-pressure ice seals the sea from the rock, moons, plankton. **To join:** move the two switches and these fields into `Rec`, or into `BodyRecord` of `planet-architecture.md` 2.6. The job alien-lands has since taken the same names (`imaginedLife`, `imaginedLand` in its TypeScript `World`) and the same rule of fitness, in code of its own. The two `World` records still have to become one. **Hook to the reef:** `Dive.life` holds the Earth-like corals of `reef-life`, `Dive.alien` the life of this job; both can stand in one scene.

`habitable()` gives a reason when it says no: no sea, frozen, boiled away, too hot (above 122 C, the highest growth known, PRIOR), no light and no heat from below. The last one matters for deep ocean planets, where ice under high pressure may cut the water off from the rock [1, 2, 3].

## 3. Worlds

| Name | What it is | Used in |
|---|---|---|
| anadyne | all sea, 5.2 km deep, orange star of 4900 K, two moons, 28 g/kg salt | most pictures |
| murex | no free oxygen; light is taken by purple bacteria | purple sea |
| lidded | small, under 1.9 m of ice where the picture is taken, thicker elsewhere | ice roof |
| natron | warm, pH 10, rich in carbonate: springs of hard water build towers | soda sea |
| gaze | one face to a red dwarf; open sea under it | red-dwarf shallows |

Moons raise tides by `3/2 (m/M) (R/d)^3 R` each. For Earth's Moon this gives .54 m, as it should (tested). For anadyne the two moons give some 19 m and 5 m at equilibrium (DERIVED): slow swells of depth in open sea, with no shore to flood.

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

## 6. How others do it, and what is taken

| Source | Method | Taken | Not taken |
|---|---|---|---|
| Abzu, as told in the Godot manual [16] | schools as copies of one still mesh, bent in the vertex shader by a few waves, each with its own phase | the same idea for the live version: 12 stored steps of one beat stand in for the shader here | - |
| Abzu's talk [17] | clear places with their own light, colour and outline | zones as places | painted colour and fog |
| Runions et al. 2007 [18] | branches compete for marked empty space | considered for roots | one recursive rule is enough here and cheaper |
| Sims 1994, and the review of Lai et al. 2021 [19, 20] | bodies from graphs of repeated parts | plates, legs, lobes and barrels as repeated parts with numbers | evolution of bodies: too slow, too wild |

## 7. Detail and cost

**The knob** is `--err`, the error allowed on screen in pixels. A shape is asked for with the error in metres at its place, which sets sides, segments, orders of branching and which small parts are made at all. It is made once for each halving. There is no distance in it (tested).

**Down the sizes:** solid with pores and small parts, solid without them, branches left out below a fifth of the error, then a share of cover in the floor's own colour (`Ground.film`, `other`), then the mean colour of the sea. **Not done:** the last solid step does not yet hand its cover to the floor's share by a fixed law, so a far slope is a little barer than a near one. From orbit the sea has one colour; blooms of `planet-ocean` are not joined to `bloom` of the world.

COUNTED for a picture 3024 pixels wide (3024 x 1701; at 3024 x 1890 the same shapes stand in a view 11 % higher). Nothing hidden is dropped.

| Place | Error, pixels | Shapes kept | Triangles kept | Memory | Copies in view | Triangles in view | Small lights | A line of sight: boxes, triangles tested |
|---|---|---|---|---|---|---|---|---|
| Shallows | .35 | 341 | 1.80 M | 124 MB | 15 892 | 25.2 M | - | 116, 5.7 |
| | 1 | 337 | 1.05 M | 75 MB | 15 890 | 8.9 M | - | 116, 6.2 |
| | 2 | 337 | .63 M | 47 MB | 15 887 | 6.8 M | - | 116, 6.6 |
| Stalk forest | .35 | 343 | 3.14 M | 214 MB | 1 812 | 17.2 M | - | 351, 11.1 |
| | 1 | 326 | 1.67 M | 119 MB | 1 812 | 9.2 M | - | 351, 12.2 |
| | 2 | 326 | 1.09 M | 80 MB | 1 812 | 6.7 M | - | 356, 13.1 |
| Rafts | 1 | 175 | .59 M | 39 MB | 5 525 | 1.4 M | - | 108, 8.1 |
| Vents | 1 | 164 | .59 M | 40 MB | 3 138 | 5.1 M | - | 56, 1.8 |
| Dark meadow | 1 | 51 | .03 M | 3 MB | 4 823 | .73 M | 2 726 | 35, .6 |
| Ice roof | 1 | 202 | .26 M | 19 MB | 1 345 | 1.3 M | - | 82, 3.6 |

- `.35` is the reference, `1` the default meant for the live renderer, `2` the cheap one. The pictures use `.35`.
- Shallows and forest are **too dear at any setting**: 7 to 9 million triangles against perhaps 2 million a frame that a laptop should spend here (OURS). From 1 to 2 pixels little is saved, because tufts and blades have a least number of parts. They need a far form for whole clumps, and hidden ones dropped.
- A sample of a picture also costs 40 light steps and, by place, 1 to 60 steps to find the floor; those belong to the water job.
- Copies cost 72 bytes each, and a shape is made in under a tenth of a second, in the background.

**For the live renderer.** The counts are of the CPU reference, which traces rays. On a GPU the copies would be drawn as instances; "in view" is before anything hidden is dropped. What must be made each frame: poses of the few near animals, the store of living light (90 000 cells), the sun map (640 x 640 x 16) and openness (44 x 44 x 28). The first can be a vertex shader; the others change slowly and can be spread over frames. A band switch changes only tissue and light by band, no shape. All of this is DERIVED; nothing here has run on a GPU.

**Against the plan** (`planet-architecture.md`):
- Life is instances and cells of the row *Plants, scatter* (2.2). Placing by seed and ground fits; nothing is placed by the camera.
- `LightList` (2.5) is a short sorted list of suns, moons and discs. **A meadow of ten thousand lamps does not fit it.** Proposal: a second kind of source beside the list, a *field of small lights* stored in cells as here, that `light_at` adds as soft light. Lava, fire and town lights need the same thing.
- Tissue should become a `Substance`: pigment bands with sources, not eight fixed bands.
- The openness and sun maps belong with *star depth*: one store of what stands in the way, for leaves, cloud and mats alike.

## 8. Rounds

| Round | Worst faults | Cure |
|---|---|---|
| 1 | leaves pale grey; glowing meadow like snow; vents in blue fog with tubes on chimney tops; giant hardly there; cave without light and shade; deep water violet | pigments moved to the short side of the light; lamps in patches, most at rest; ground rule for tubes; giant inside the sighting distance |
| 2 (close views) | walkers with faces like toy beetles; hammered skins; mint-green growths; swimmers gone from the frame | shields with plates and a skirt, no face; relief at three sizes; duller bone; motion counted from the picture's own moment |
| 3 | bounce light in the cave ignored the roof; violet at depth; soda sea a green fog | bounce follows openness; dissolved matter takes the violet; clearer water |
| 4 | living light grey and orange; purple too blue; moons lost in the day sky | the 1e-12 floor in the shared colour function; stronger green absorption; evening light |
| 5 | the same swimmer in four seas; curtains hanging below the ice; dull cave; rafts with clean scalloped rims; giant's paddles cut off square, mouth like a shuttlecock; beads for skin | animals chosen by world and place; strings begun inside the ice; lamps and a denser garden; fringes; rounded worn paddles, basket of plates; weaker cups |

One bug worth remembering: the sine of pi is slightly negative in 32 bits, and a fractional power of it is not a number. One such point made rays run for ever, and drawing some 60 times slower. Shapes now drop such points and a test counts the work of a ray.

**Clips.** The dive is nine places joined by fades of half a second, 16 frames a second, not one unbroken take. Between frames the pulse clip changes evenly (largest step 1.6 times the mean), so nothing pops across the whole picture; small changes of detail were not looked for. The full-size stills and clips were drawn before the last merge from `underwater`; four places were drawn again small after it and look the same.

## 9. What still gives each picture away

- **All of them:** plants do not sway together with the swell; near skins repeat one kind of bump; animals are sound but plain, with no wear, scars or growth on them.
- **Planet from orbit:** the clouds are those of a planet the size and spin of Earth, drawn by `planet-clouds` over an all-sea map, not of this world's longer day. The two moons share one kind of ground. Cloud grain shows in smooth decks.
- **Sea with moons:** some cloud edges are combed into fine teeth, a fault of the stored sky; the sea is a little too even.
- **Upward view:** mats are black cut-outs; a real eye would see some brown in them. The moons should also throw glints.
- **Shallows:** domes are too large and round-shouldered, like boulders with skin; their bare flanks have no holes, sand line or small guests. Sand meets them too cleanly.
- **Stalk forest:** leaves are all clean and whole, none torn, spotted or overgrown.
- **Rafts:** the underside is dim and plain; roots kink in straight pieces close by.
- **Twilight slope:** baskets and fans all stand well apart, each a specimen; no crowding, nothing broken or lying down.
- **Cave garden:** the far half falls into even dark; the shaft of light is weaker than photographs of such places show; roots crowd the roof more than anything grows on the walls.
- **Brine lake:** the mirror is faint, and the shore lacks the sharp dark line of real ones; tubes are too alike in height.
- **Vent city:** the front thicket is one kind at one height, and black where the lamps miss; the right-hand tower's shelf is a plain slab; pale crust on the towers is too clean.
- **Giant:** its outline is good; its skin has no detail when a clip brings it near.
- **Open dark:** lamps of the meadow are round dots of nearly one size far off; the diver's light has no beam.
- **Ice roof:** strings and straps are stiff and meet the ice on a clean line, with no holdfast or shade where they enter, so at first look some seem to hang from nothing; the roof lacks fine crystals close by.
- **Soda sea:** the dullest picture: haze hides the towers' form, and turf on them is too thin to see.
- **Purple sea:** colour is right for the pigments given but close to a filter; little else in it says "no oxygen".
- **Red dwarf's sea:** light is greener and less strange than expected, since water takes the red whatever the star.
- **Stone hoops:** the hoop shows no reason for its shape, which is the point of the switch, but it also lacks rubble below.

## 10. Next

1. Make one record of the two `World`s, here and in alien-lands, inside the shared planet record. Their night light and this one's store of living light should also become one.
2. Hand cover from the last solids to the floor's share by a law, and blooms to the orbit colour.
3. Slow sway: stalks and tufts stand still in clips; only swimmers, light and water move.
4. Shadows of living light. Today it passes through bodies.
5. More bands. Two places were drawn in near infrared (`bands/`); under water thermal infrared shows only the water against the lens. Tissue is known only between the pigment bands given; no measured value exists for imagined life, so the interface must say so.

## 11. Sources

No paper site could be opened from here. Everything marked SUMMARY was seen only as a search summary, and the numbers taken from it are marked by that. Open the paper before relying on one.

1. Rigby and Madhusudhan 2024, On the Ocean Conditions of Hycean Worlds. https://arxiv.org/abs/2402.12330 SUMMARY
2. How Deep Is the Ocean? 2021. https://arxiv.org/abs/2106.02061 SUMMARY
3. The unstable CO2 feedback cycle on ocean planets, 2015. https://arxiv.org/abs/1507.01727 SUMMARY (title only)
4. Kiang et al. 2007, Spectral signatures of photosynthesis II. https://arxiv.org/abs/astro-ph/0701391 SUMMARY
5. Constraints on Aquatic Photosynthesis for Terrestrial Planets Around Other Stars, 2019. https://arxiv.org/abs/1912.04301 SUMMARY
6. Coelho et al. 2024, Purple is the new green. https://arxiv.org/abs/2404.10105 SUMMARY; the band positions are PRIOR
7. Haddock, Moline and Case 2010, Bioluminescence in the Sea. https://core.ac.uk/download/19158042.pdf SUMMARY
8. Haddock and Case 1999, Bioluminescence spectra of shallow and deep-sea gelatinous zooplankton. https://link.springer.com/doi/10.1007/s002270050497 SUMMARY
9. Ocean Optics Web Book, Bioluminescence. https://oceanopticsbook.info/view/light-and-radiometry/level-2/bioluminescence SUMMARY
10. Gazzola, Argentina and Mahadevan 2014, Scaling macroscopic aquatic locomotion. https://www.doi.org/10.1038/NPHYS3078 SUMMARY; the factor .03 is PRIOR
11. Sanchez-Rodriguez, Raufaste and Argentina 2023, scaling of swimming speed. https://arxiv.org/abs/2301.10466 SUMMARY
12. Bale et al. 2015, Convergent Evolution of Mechanically Optimal Locomotion. https://pmc.ncbi.nlm.nih.gov/articles/PMC4412495 SUMMARY
13. Jellyfish propulsion, jetting and rowing. https://pmc.ncbi.nlm.nih.gov/articles/PMC6458386 SUMMARY
14. Gemmell et al. 2013, Passive energy recapture in jellyfish. https://pmc.ncbi.nlm.nih.gov/articles/PMC3816424 SUMMARY
15. Zaneveld and Pegau 2003, Robust underwater visibility parameter. https://misclab.umeoce.maine.edu/ftp/classes/OO2017/readings/Zaneveld_visibility_OX2003.pdf SUMMARY
16. Godot manual, Animating thousands of fish. https://docs.godotengine.org/en/stable/tutorials/3d/vertex_animation/animating_thousands_of_fish.html SUMMARY
17. Nava 2017, Creating the Art of Abzu. https://gdcvault.com/play/1024409/Creating-the-Art-of-ABZ SUMMARY (existence only)
18. Runions, Lane and Prusinkiewicz 2007, Modeling Trees with a Space Colonization Algorithm. https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf SUMMARY
19. Sims 1994, Evolving Virtual Creatures. https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/sims.pdf SUMMARY
20. Lai et al. 2021, Virtual Creature Morphology, a review. https://eprints-gro.gold.ac.uk/30008/1/review_virtualcreatures_cameraready.pdf SUMMARY
21. NOAA, The Brine Pool. https://oceanexplorer.noaa.gov/explorations/02mexico/background/brinepool/brinepool.html SUMMARY: a surface, a shoreline, mussels along it
22. NOAA, How sulfide chimneys grow. https://pmel.noaa.gov/eoi/nemo/explorer/concepts/sulfides.html SUMMARY: a collar of anhydrite first, sulfides inside later, over 10 m high, then collapse
23. New type of hydrothermal vent looms large (Lost City, to 60 m). https://www.sciencenews.org/article/new-type-hydrothermal-vent-looms-large SUMMARY
24. Kempe et al. 1991, Largest known microbialites, Lake Van. https://www.nature.com/articles/349605a0.pdf SUMMARY; a 2023 study found 9 and 15 m: https://archimer.ifremer.fr/doc/00859/97072
25. Ikaite tufa towers in Ikka Fjord. https://archives.datapages.com/data/sepm/journals/v72/data/071/071001/0176.htm SUMMARY: to 18 m
26. Hu and Yang 2014, ocean heat transport on tidally locked planets. https://pmc.ncbi.nlm.nih.gov/articles/PMC3896211 SUMMARY: open water stretched along the equator
27. Johnsen 2005, The Red and the Black. https://complete.bioone.org/journals/integrative-and-comparative-biology/volume-45/issue-2/45.2.234/The-Red-and-the-Black--Bioluminescence-and-the-Color/10.1093/icb/45.2.234.full SUMMARY: deep animals red, black or clear
28. Ice algae and platelet ice. https://www.sciencelearn.org.nz/resources/antarctic-life-microalgae SUMMARY
29. Giant kelp canopy: .03 to 8 m2 of blade a m2 of sea, light under it down to 10 %. https://int-res.com/abstracts/meps/v375/p101-112 SUMMARY

READ in the repository: `COMMON.md`, `LOOK.md`, `PLANETS.md`, `planet-architecture.md`, the code of `underwater`, `planet-ocean` and `planet-water`; in part `universe-architecture.md`, `reef-life`, `planet-clouds` and `planet-climate`.
