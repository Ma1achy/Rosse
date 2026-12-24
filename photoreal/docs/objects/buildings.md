# Buildings and boats

Code: `photoreal/tools/objects/buildings/` on `cloud/buildings`. Pictures: branch `cloud/buildings-images`. Started 24 December 2026 from `cloud/living-places`; the sea is that of `cloud/ocean-2`.

One builder makes a cottage, an abbey, a glass tower and a freighter from the same few hands: faces laid piece by piece, beams, turned shapes, sheets. What gets built follows from the plot, the weather, the stuff to be had, the purse and the people's habits. Any of it can be asked for at any year, kept up or left to fall.

Labels: READ (full text), SEARCH (only search summaries seen), PRIOR (memory), DERIVED, MEASURED (by our own program), COUNTED, OURS (our choice, no source).

## 1. How it works

| File | Holds |
|---|---|
| `plot.ts` | The interface with settlements: `Plot` in, `Standing` out; and `Body`, whom the house is for |
| `needs.ts` | `answer(plot)`: pitch, cover, walls, floors, openings, each with its reason in words; `habits(seed)`; `dwelling(plot)`: the wings |
| `matter.ts` | 56 building stuffs: weight, strength, years, piece sizes and joints, reflectance |
| `solid.ts` | `Face` (a sheet with an outline and holes: wall, tower, roof slope), `Hands.lay`, `sheet`, `ring`, `beam`, `block`, `turned` |
| `roof.ts`, `open.ts`, `house.ts` | roofs and covers; windows, doors, tracery; a wing with its walls, floors, hearths, buttresses |
| `great.ts` | drums, battlements, colonnade, heap, framed tower, lantern, mill sails, bridge |
| `kinds.ts`, `others.ts` | the records of all kinds; houses for two bodies that are not ours |
| `stand.ts`, `standing.ts` | the structural check; `build(plot)`, the answer handed back to settlements |
| `age.ts`, `growth.ts` | stains; `fate(years)`; ivy and turf |
| `boat/` | `hull.ts` lines and planking, `float.ts` weight, balance and motion, `rig.ts` ropes and sails, `boats.ts` the records, `afloat.ts` boats in the water, `sea/` the waves of ocean-2 as a list |
| `scene.ts`, `views.ts`, `run.ts`, `sheets.ts`, `clip.ts`, `boat/clip.ts` | places, pictures, clips |

**Needs to form.** Nothing asks for a country or a style. Flat roofs appear below .4 m of rain a year without snow. Otherwise the cheapest cover that the purse calls durable wins, and its pitch rises with rain and snow, falls with gales. Walls take what lies near and thicken with heat, cold and height. Floors rise with the price of land. Openings follow glass, sun, cold and damp heat. What is left (window bars, brace pattern, colours, ridge, jetty) comes from the seed of the people; colours and wash are partly each owner's own.

**Laying.** Courses are shared by all faces of a building, so they meet at the corners and quoins alternate. Sills and heads are set on a course line. Each stone has its own cut, tilt, proud height and tone. Pieces stop at openings, gables and arches. Finer than a piece, the skin is asked in three dimensions at the point itself (`living-ground/draw/src/built.rs`), so nothing stretches round a corner.

**Detail by size on screen.** For a pixel of size p and a course of height h: p < .045 h broken outline, < .16 h bevel, < .5 h flat piece with its own tone, above that a sheet with the mean tone. The clip blends neighbouring levels over a whole range of size. Layout draws its chance by address, detail apart from it, so each level lays the same stones in the same tones (tested). The first clip showed why: there every level had a wall of its own, and one melted into another.

## 2. The structural check

`stand.ts` follows each load to the ground: rafters, ties, joists, posts (crushing, buckling, wind on braces), stilts, masonry walls (crushing, slenderness, push line inside the thickness, footing), lintels, arches, drums in a gale, stone beams, heaps, framed towers (columns, core sway under H/400). 1 is the edge; every margin used is a hand formula, not a frame analysis.

Tests build all 20 kinds for 8 seeds, 203 houses from chance plots in 7 climates, and the two houses for other bodies for 8 seeds: every one passes. The check changed designs, which was its purpose: crossing piers of the abbey became thicker and of cut stone, brick rows of three floors got thicker walls, the warehouse a wider footing, lean-tos in gales a thicker brick.

## 3. Ruin

`fate(years)` returns the share of cover, rafters, floors and joinery that is gone and the height of every wall head. Order: cover; then timbers it kept dry; floors; wall heads, soonest over openings and last at corners and buttresses; then walls. Lead goes early where there are neighbours, because it is worth stealing. A fallen arch takes its tracery with it. Loose stone lies at the foot by what is lost, sinks and grasses over; ivy, turf, then trees come in. The rates are OURS, set to rough published orders (thatch 15 to 50 years, SEARCH; wall flora best on walls of 100 to 500 years, SEARCH). Neither a year-by-year record nor a collapse simulation stands behind them.

## 4. Boats

A hull is a record of lines: length, beam, depth, sheer, rocker, fullness, section, rake. The same shape gives planks and displaced water.

| Boat | Length, beam (m) | Weight (t) | Draught (m) | GM (m) | Roll period (s) |
|---|---|---|---|---|---|
| raft | 5.6, 2.5 | 1.7 | .16 | 3.9 | 1.0 |
| rowing | 4.5, 1.55 | .16 | .09 | .62 | 1.6 |
| fishing | 10.8, 3.7 | 11.3 | .78 | .51 | 4.1 |
| sailing | 7.6, 2.45 | 2.1 | .37 | .41 | 3.1 |
| barge, 74 t aboard | 25, 5.4 | 111 | 1.04 | 2.0 | 3.0 |
| ferry | 44, 12.4 | 415 | 1.25 | 5.9 | 4.1 |
| freighter, 35 % laden | 132, 20.6 | 9560 | 4.5 | 5.4 | 7.1 |

MEASURED by our program. The box test agrees with the closed form to 1e-6 m in draught and 1e-3 m in GM.

- *Waterline*: sink, trim and heel are solved from the weights aboard. The painted line is a mark; the water comes where the load puts it. Overload a rowing boat with 4 t of stone and it goes down.
- *Sails*: let out until the wind over the deck meets them at 17 degrees, flatter and more twisted in strong wind, reefed above 9 m/s, shaking when pointed at it. Their push heels the hull until its righting arm answers.
- *Waves*: `sea/` compiles the spectrum file of ocean-2 and hands out about 370 waves. Picture and boat read the same list.
- *Motion*: each wave, averaged over length, breadth and draught, drives heave, pitch and roll as damped springs. A closed form of time: no memory, any frame from its time alone.
- *At a mooring*: the heading where wind on the topsides and tide on the hull balance, so boats of different build lie differently.
- *Wreck*: the same record with planks and ribs lost, on the sand.

Weak: only the longer waves' slope moves the hull; no slamming, no water on deck, no spray. The wake is a Kelvin wedge drawn by hand. Ferry and freighter have too little steel weight for their size and so sit a little high. No crews.

## 5. Other bodies

`Body` holds height, width, reach, the load one can lift, the slope it can walk and wing span. A six-limbed people that does no fine work above a metre stands on what it has built: corbelled cells with a walkable ramp wound round them, doors 1.6 by 1.1 m, a stone that rolls shut. Fliers who carry 1.6 kg a flight build thin-necked towers of clay pellets, with doors from 4 m up, a perch before each, and no stairs. Both pass the same check. Still OURS by hand: the choice of cell and tower as forms. A true generator would search forms from the body.

## 6. Research

The network here opens search but not the pages themselves, so every source below was seen as a SEARCH summary only and none was read in full. Figures from them are marked so. That falls short of the brief; a job with open network should read 1 to 4, 8 and 17 before the next round.

| # | Source | What we took |
|---|---|---|
| 1 | Müller, Wonka, Haegler, Ulmer, Van Gool 2006, Procedural Modeling of Buildings | Mass first, then faces split again and again. We keep the order but let needs, not a style rule, choose |
| 2 | Wonka and others 2003, Instant Architecture | Split rules and attributes carried downward |
| 3 | Lipp 2007 and 2008, CGA editing | Picking one part by hand must survive a new seed: records, not code |
| 4 | Whiting, Ochsendorf, Durand 2009, Structurally-Sound Masonry Buildings | Free sizes are tuned until it stands. We check by hand formula instead of a quadratic program |
| 5 | Heyman, The Stone Skeleton; Boothby and Coronelli 2024 | No pull, stresses low, safety is where the push line runs |
| 6 | Legakis, Dorsey, Gortler 2001, Feature-Based Cellular Texturing | Bricks turn corners; stones frame windows; patterns line up between faces |
| 7 | Sperl 2013, brick textures as cells | Rows by true bond, with cuts at borders |
| 8 | Dorsey, Pedersen, Hanrahan 1996, Flow and Changes in Appearance | Stains start at sills and ledges and run down; ours is a closed form, theirs particles |
| 9 | Dorsey and others 1999, Weathered Stone | Moisture in the skin decides colour |
| 10 | van Dongen 2008, Interior Mapping | Planned live form of rooms; the reference builds real rooms |
| 11 | Brick bonding (Designing Buildings; Hammett) | Flemish and English bond, one brick 215 mm |
| 12 | Babergh and Mid Suffolk, roof coverings; Homebuilding, roof pitch | Thatch near 50 degrees, slate and plain tile from 20 to 35 up |
| 13 | Thatching Advisory Services; Thatchinginfo | Life 15 to 50 years by stuff, ridge renewed every 10 to 20 |
| 14 | New Forest NPA; UWE, House Ages: timber frames | Post and truss, jowls, short braces in pairs |
| 15 | Studies of courtyard and stilt houses (Emirates, Kashan, Hijaz, Lampung) | Thick walls and night cooling in dry heat; open floor below in damp heat |
| 16 | Wikipedia and castle guides: curtain walls, merlons | Walls 2 to 6 m thick, 9 to 13 m high |
| 17 | Edwards 2003 and the Great Pyramid literature | Seked 5 1/2 palms, blocks of 2 to 3 t, courses thinner upward |
| 18 | Vitruvius IV.3 (Morgan) | Doric column 14 modules high; ours 5.3 diameters, nearer the older temples |
| 19 | CTBUH notes; study of 75 supertall towers; structuremag on slender towers | Slenderness 7 to 9; core, outrigger and tube by height |
| 20 | NPS and Designing Buildings on lighthouses; Smeaton | Base 5.8 m, wall 1.4 m, curved taper; 14 miles from 46 m |
| 21 | Historic England, Plants on Walls; Segal 1969; Jim 1998 | Turf shelters a wall head; richest walls 100 to 500 years old |
| 22 | FAO small-craft stability; UK MCA MGN 503 | Roll period .8 B / sqrt GM; seconds not above beam in metres |
| 23 | Jensen, Mansour, Olsen 2004, closed-form ship motions | Motion from main sizes alone; formulas are OURS, not theirs |
| 24 | Clinker building: Gartside; Tayside report on medieval boat timbers; Souppez 2023 | Strakes 100 to 180 mm, laps near 19 mm |
| 25 | Sail trim notes; Day 2017, dinghy performance prediction | Angle, fullness, twist; heel where moments balance |

## 7. What a picture must show, and does it

| Feature | Shown |
|---|---|
| Stones each their own, courses that meet at corners | yes |
| Thatch with rounded brows, cut eaves, a second coat at the ridge | yes; from 10 m the combing looks a little like fur |
| Glass that mirrors in broken panes, rooms behind | yes; rooms are bare |
| Timber that leans and sags | yes |
| Stains below sills, damp feet, soot | yes, soft; no salt, no flaking coats with an edge |
| Ruin in the true order, heads ragged, ivy, turf | yes |
| Hulls with weight in the water, reflections, broken water at the bow | yes; foam is thin |
| Sails with fullness and twist | yes |
| Signs of use: wood, washing, barrels, nets, curtains | some; no smoke is drawn (the place of it is known), no worn steps |
| People and beasts | none |
| Lit rooms at night | the lamp of the lighthouse only |

## 8. What can be remixed

- *Records*: `Plot` (all numbers may vary; climate and stores hang together), `Body`, `Wing`, `Drum`, `Roof`, `Lines`, `Skin`, `Sail`, `MATTER`. A roof, a wall specification, an opening, a hull or a sail set can be taken from one record and put into another by name.
- *Still one-offs*: the castle's plan, the temple's order, the ship's deck houses and the forms of the two alien houses are functions with a seed, not records in a file. They should become data.
- *Clashes*: thatch on party walls, brows under stiff covers and boards on stilts are ruled out in `needs.ts`; other mixes are not guarded.

## 9. Cost

Counts for a screen 3024 wide with a 60 degree lens (`node cost.ts`, COUNTED; seconds MEASURED on one server core while other work ran, so read them as upper bounds). Full meshes with nothing culled, backs and insides included.

| Kind | 6 m | 30 m | 150 m | 750 m | pieces at 6 m | MB at 6 m | s to make |
|---|---|---|---|---|---|---|---|
| cottage | 367 k | 114 k | 14 k | 7322 | 5278 | 13.1 | 2.8 |
| slate | 66 k | 42 k | 12 k | 2340 | 3124 | 1.8 | 0.1 |
| framehouse | 116 k | 78 k | 27 k | 17 k | 8065 | 3.7 | 0.6 |
| snow | 462 k | 120 k | 8680 | 5136 | 2232 | 18.2 | 3.6 |
| stilt | 645 k | 176 k | 15 k | 13 k | 1027 | 25.3 | 4.4 |
| court | 62 k | 57 k | 50 k | 50 k | 469 | 1.9 | 0.4 |
| mudtower | 42 k | 37 k | 33 k | 33 k | 604 | 1.2 | 0.3 |
| farm | 589 k | 271 k | 89 k | 33 k | 49880 | 18.4 | 1.5 |
| row | 841 k | 472 k | 134 k | 97 k | 69369 | 24.7 | 2.7 |
| church | 511 k | 287 k | 103 k | 33 k | 23563 | 13.5 | 1.6 |
| abbey | 645 k | 618 k | 229 k | 99 k | 37830 | 19.0 | 2.7 |
| castle | 3242 k | 2017 k | 610 k | 133 k | 188587 | 78.9 | 6.4 |
| pyramid | 588 k | 588 k | 588 k | 587 k | 26099 | 13.2 | 0.7 |
| temple | 352 k | 348 k | 336 k | 316 k | 3181 | 10.0 | 1.1 |
| light | 98 k | 85 k | 71 k | 32 k | 5565 | 2.9 | 0.4 |
| mill | 298 k | 75 k | 13 k | 13 k | 28263 | 7.6 | 0.4 |
| warehouse | 1394 k | 692 k | 85 k | 53 k | 131846 | 36.6 | 2.4 |
| tower | 248 k | 245 k | 196 k | 90 k | 10857 | 7.3 | 0.6 |
| flats | 194 k | 191 k | 191 k | 191 k | 12624 | 6.9 | 1.2 |
| bridge | 200 k | 92 k | 32 k | 9858 | 7896 | 4.7 | 0.3 |
| raft | 3752 | 3736 | 2872 | 2872 | 122 | 0.1 | 0.0 |
| rowing | 17 k | 9672 | 5232 | 5232 | 420 | 0.6 | 0.1 |
| fishing | 36 k | 29 k | 16 k | 15 k | 332 | 1.2 | 0.3 |
| sailing | 36 k | 22 k | 11 k | 11 k | 686 | 1.2 | 0.2 |
| barge | 22 k | 22 k | 13 k | 9270 | 143 | 0.7 | 0.1 |
| ferry | 28 k | 28 k | 23 k | 16 k | 526 | 1.0 | 0.1 |
| freighter | 47 k | 47 k | 46 k | 38 k | 1014 | 1.7 | 0.2 |

- About half of a mesh faces away or stands indoors, so a street at eye height should draw near half of these numbers (DERIVED).
- Pyramid, temple, courtyard house, tower and housing do not thin out with distance as they should: their blocks, drums and panes have no far form yet. That is the first thing to mend.
- Thatch near by is mostly loose straws: 900 straws a square metre over some 110 m2, two triangles each, is near 200 k of the cottage's 367 k (DERIVED). A page of relief would carry it from 4 m on.
- A boat's motion costs one pass over some 370 waves on the processor for each boat and frame, about 30 k sines and cosines; a hull far off needs only the longest twenty.

## 10. For the engine

| Piece | Exists here | Missing | Depends on |
|---|---|---|---|
| Interface with settlements | `plot.ts`, `standing.ts` (dwellings; other uses are built by kind, not yet from a plot) | `cloud/settlements` copied this interface and the builder as they stood early in the day and sets our houses on its plots near the eye (seen in its document at the end of this job, not tested here). It should take the later repairs: levels that lay the same stones, owners who differ, fitting arches, and `standing.ts`. Its towers are still its own blocks | settlements |
| Builder in a worker | TypeScript, one thread | output as pages keyed by address; a budget per page | octree pages |
| Near pieces | meshes of 8 to 24 triangles a stone | instanced stones with a shared set of shapes; culling | raster pass |
| Middle form | flat pieces with tone | relief and joint width kept in a wall page (height, tone, wetness) | surface pages |
| Far form | sheet with mean tone | roughness and self-shadow of the lost relief; whole towns as blocks with the same mean | light contract |
| Rooms | real floors, walls, curtains | planes in the shader (source 10) | - |
| Glass | mirror or straight through | sorting with the water and sky mirror chain | reflections |
| Skins | `built.rs` | same laws in WGSL; reflectance by wavelength in place of three numbers | substances |
| Boats | hull, floating, motion as closed forms | reading waves from the engine's own tiles; wake in the water module | water module |

Build order: interface; wall pages with the middle form; near stones; roofs; windows; far blocks; boats; ruins. The first thing to test is a wall seen at a low angle from 1 m to 1 km with raised contrast, since joints are the likeliest thing to shimmer.

## 11. Rounds

1. Grey sheet and first cottage. Wrong: far too much lichen, plastic eaves, pyramid gaps into nothing, no lamp tower at all.
2. Kinds in their land. Wrong: suns behind the houses, milky sea (rays going down came back with horizon light), stretched cliff, reeds before the bridge.
3. Ruins, other bodies, wreck. Wrong: old tower untouched by a thousand years, arches as thin hoops, shutters through the roof.
4. Lane, 24 seeds, clips. Wrong: all seeds one household in one colour, camera through a tree, mortar in front of brick.
5. Repairs and full-size pictures. Wrong: planks and stones in the air, a street that ended in nothing, sheared courses on the bridge, and other stones at each level of detail. Mended. The still pictures were drawn before the last of these repairs: the same seeds now give the same houses with other stones.

No photographs could be opened from here, so nothing was laid beside a real one, and no fresh judge has seen the pictures. The judging is the maker's own.

## 12. What works, what does not

**Works**: walls, roofs and hulls hold up from a kilometre to an arm's length; houses follow climate, stuff, purse and land price and differ for a reason; everything passes the structural check; one abbey at any year; boats at their true waterline, leaning to their sails, riding the picture's own waves; the same seed gives the same mesh bit for bit.

**Does not, or not yet**
- *Thatch*: brows and eaves look moulded from 10 m; the cut edge should show thousands of ends.
- *Timber frames*: braces meet posts without joints or pegs; some studs taper oddly at windows.
- *Glass towers*: too dark and too much alike along a street; no signs, doors, shops or street life. The street picture is the weakest of the city.
- *Freighter and ferry*: clean, simple masses; no plates' seams seen, few fittings, no crew. They read as models at a second look.
- *Wreck*: planks end square and thin; real ones split and curl.
- *Pyramid*: blocks too even in tone, no slope of rubble at the foot.
- *Paint and planks at arm's length*: the finest noise shows square grain, seen on the door at the end of the clip.
- *Mud and lime coats*: soft clouds of tone; no cracks, no flakes with an edge, no drips from the poles.
- *Lighthouse shelf*: the seaward edge is still a height map and smears; it needs rock with sides from `cloud/rock-look`.
- *Lane*: one far cell of bushes hangs like green mist before the church.
- *Castle*: only its gate side has been looked at; the yard is empty.
- *Not drawn*: smoke, worn steps, people, beasts, lit rooms, furniture beyond curtains, dormers in stiff roofs, vaults under the abbey roof, a watermill.
- *Village*: the lane here is laid out by hand; true villages are those of `cloud/settlements`.
- *Kinds other than dwellings* take their sizes from their records, not from a `Plot`.
- *Physics*: hand formulas without earthquakes, snow drifts or settling ground; ruin rates are ours.
- *Wavelengths*: walls and hulls keep three colour numbers, not spectra. In the near infrared they are guessed from brightness and the sky is left in colour; the thermal sheet uses one warming figure for every built stuff.

**Clips**: `boats-in-a-breeze.mp4`, 120 frames, each from its time alone. `kilometre-to-latch.mp4`, 216 frames, five levels of the house blended by size on screen; land and trees keep one level throughout, so it proves the house, not the forest. Mean brightness changes by .37 of 255 from frame to frame as a rule and by 3.5 at most, where a grass stem passes the lens at frame 160.
