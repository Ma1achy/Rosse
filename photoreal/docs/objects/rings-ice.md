# Rings of ice, from orbit to single pieces

23 Dec 2026, second pass. Code: `photoreal/tools/objects/ringed-giants/`: `swarm/` (Rust: places, motion, shapes, light, whole rings), `swarm.py`, `swarmviews.py`, `ringrecord.py`, `swarmclip.py`, `norepeat.py`, `live.py`. Pictures: branch `cloud/rings-ice-2-images`. The first pass (`packing.py`, `pieces.py`, `nearby.py`, `iceviews.py`) is kept for comparison only.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR as in the shared rules; OURS is our choice. **Paper, agency and image sites were refused by the network in both passes. Nothing here is READ, and no photograph was opened.** SECONDHAND means a web-search summary of the named source; PRIOR means from memory.

## 0. The owner's two questions

**"The rocks look like they are repeating on a grid?"** Yes, they were: one 64 m block, copied side by side. It is gone. Every piece now has its own seeded orbit, and nothing is copied at any distance. Section 3 has the proof.

**"Can the rings orbit in different directions, also the rocks in the rings?"** Whole rings: yes, at any tilt and either way round (section 5). Rocks inside one dense ring: no. Two pieces going opposite ways would meet at some 35 km/s, and in a ring as dense as Saturn's that happens within a thousandth of a second. What does happen inside a ring, and is now drawn: inner pieces overtake outer ones, all swing in and out and up and down, and all tumble about any axis.

## 1. How is it supposed to look?

**Like dirty snow in hard sunlight: bright, warm cream lumps with white broken places, black sky between them, and very little sparkle.** The earlier picture was grey because of its exposure. The ring's own brightness was about right.

- *Bright.* Near full light the B ring sends back 0.5 to 0.7 of what a white card would, more than Saturn's clouds do. With the Sun to the side it is far darker (table below), and a camera must open up for it.
- *Warm.* It is nearly all water ice, but a few per cent of dirt takes out blue and violet light. Clean ice would be white.
- *Matt.* The skin is a fluff of grains thousandths to hundredths of a millimetre wide. It scatters like snow, not like glass.
- *Lumpy.* Loose heaps, slowly turning, forever knocked apart and stuck together.

**What nobody has seen.** No camera has resolved one ring piece. The best Cassini pictures show some hundreds of metres. Sizes, thickness, grain size and dirt are measured from starlight, radio, spectra and heat. Shape, broken faces, frost crumbs, how light glows at an edge, and every glint in our pictures are informed guesses. NASA's own drawings are guesses too.

| Quantity | Value | Basis | Used |
|---|---|---|---|
| Water ice | 90-95 %, the rest carbon-like or reddish organic matter, mixed in the grains; C ring and Cassini Division dirtier | SECONDHAND, VIMS (Filacchione, arXiv 1203.6230; Nicholson 2008) | colour by ring |
| Grain size of the skin | 5-20 micrometres | SECONDHAND, Nicholson 2008 | matt skin, short light paths |
| Share of sunlight sent back, all angles | about 0.55 for A and B; C falls from 0.4 to 0.1 inward | SECONDHAND, Morishima 2010 | ours at 0.65 um: B .74-.86, A .72, C .26-.33, Division .44 |
| Red against blue | A and B reddest, C and Division less so | SECONDHAND, arXiv 1203.6230. Actual ratios PRIOR (Cuzzi 2002: blue 0.62, green 0.87 of red for B) | tints in `ringmodel.py`, made less brown here |
| Angle | strongly back toward the Sun; a power law of the angle, exponent 3.09 | PRIOR, Dones 1993; direction confirmed SECONDHAND, Spilker, EPSC 2011-549 | sheet and pieces |
| Bright surge | half-width 0.2 deg (A, B), 0.26 (C), 0.28 with 1.47-fold rise (Division); from light waves adding up in the grains | SECONDHAND, Deau 2013; Salo & French 2010 (arXiv 1007.0349) | 0.3-0.5 deg, 1.5-fold plus a wide 1.25-fold part |
| Sizes | n(a) ~ a^-q; q 2.7 (inner A) to 3.0 (outer A), 3.1 (C), 2.8 (Division); largest some 5-10 m; smallest in C 4 mm; dust nearly absent | SECONDHAND, Zebker 1985; Harbison 2013 (arXiv 1312.2927); French & Nicholson 2000 | section 3 |
| Smallest loose pieces in A and B | tens of cm: smaller ones are stuck to larger | PRIOR, French & Nicholson 2000. The searches gave conflicting figures | 16 cm |
| Wakes | A: 30-60 m apart, streaks 10-30 m wide, leaning about 20 deg, height under 0.12 of width in one fit; B: flatter, closer | SECONDHAND, Esposito 2022; Colwell 2006, 2007 | 60 m, 22 deg |
| Texture of a piece | "more like a fluffy snowball than a hard ice cube" (from heat measurements) | SECONDHAND, NASA | fluffy heaps |

**Thick and thin places.** Light falls off as exp(-depth / sine of its height). The B ring (depth 1 to over 5) is brilliant on the sunlit side and nearly black from below. The A ring (0.5) and C ring (0.1) glow from below.

**How often would you see a glint?** DERIVED, by `pieces.glint`. A clean flat face mirrors the Sun only into a narrow cone, set by the spreading of light at so small a mirror. If clean faces cover 2 % of the skin (OURS):

| Face | Glints at once per square metre | As bright as a white card this wide |
|---|---|---|
| 0.1 mm | 7.6 | 3 mm |
| 0.25 mm | 0.19 | 16 mm |
| 0.6 mm | 0.006 | 93 mm |
| 1 mm | 0.0008 | 260 mm |

So settled frost shows faint sparkle within a few metres and a rare hard flash beyond. The measured grains, hundredths of a millimetre, are too small to flash at all. Facing the Sun, mirrors work better at a shallow angle and the glitter grows. A young, clean ring is given four times as many (OURS).

**Light inside.** Pure ice takes out red first: light travels about 200 m in blue and 2 m in red (SECONDHAND, Warren & Brandt 2008), so deep clean ice looks blue. Ring ice does the reverse, because its dirt takes out blue. We let light creep 5-6 cm in A and B, 1.5-2 cm in the dirtier rings (OURS, and the generous end: 10-micrometre grains packed as snow would give about a centimetre or less), with blue lost sooner the redder the piece. It shows at thin edges and only from a few metres.

## 2. White card and exposure

A white matt card facing the Sun is 1.0. At Saturn it receives 133,000 / 9.58² = 1,450 lux, like a bright overcast day on Earth. `whitecard.py` prints this table (before the small colour change below).

| Sun-ring-eye angle | B at 107,000 km | A at 128,000 km | Division | C | B printed, old exposure 1.4 | B printed, exposure 3 |
|---|---|---|---|---|---|---|
| 0.5 deg | .71 | .54 | .16 | .07 | 241 229 205 | 255 252 246 |
| 6 | .52 | .38 | .11 | .05 | 224 211 185 | 255 245 226 |
| 45 | .23 | .16 | .045 | .02 | **165 152 130** | 223 208 181 |
| 90 | .10 | .06 | .014 | .006 | 115 103 87 | 163 147 125 |
| 130 | .063 | .031 | .006 | .003 | 93 82 68 | 133 118 98 |

The card itself prints 244 at exposure 1.4. `rings-close.png` was taken at about 45 degrees and exposed for the card, so the B ring came out mid grey-brown. **The exposure was wrong, not the brightness:** 0.5-0.7 near full light is what Hubble is reported to see (PRIOR, about 0.6). Pictures of rings are now exposed for the ring, as Cassini's are; the views use 1.7 to 14 depending on angle, written in `iceviews.py`. One thing was wrong in the colour: pieces had been given the ring's colour, but light that bounces between pieces deepens it. Their tint is now paler (blue .60 to .69 of red at 0.46 um) so that the ring as a whole comes out right.

Real limits: when the ring is exposed properly, Saturn often burns out, as in real pictures; stars are shown 40 times too bright (8 in the flight).

## 3. The pieces: no block, no grid

`swarm/place.rs`. The same seed, place and time always give the same pieces, for every viewer.

1. **Size classes.** Each covers a factor of two in radius and has its own cells. A cell is a seat in a lane along the orbit; one loose pile sits in each.
2. **Orbits instead of jitter.** A pile swings round its lane with a random (Gaussian) eccentricity, at least 0.7 lane widths wide. Real rings have this swing. It also hides the lanes: what is left of them in the mean density is exp(-2 pi² 0.7²), or 6 parts in 100,000 (DERIVED).
3. **Ropes push, they do not choose.** Wakes displace piles instead of deleting them, so mass is kept and clumps cross cell borders at every size (section 4).
4. **Loose piles.** 45 to 74 % of the smaller pieces lean on larger ones, touching their real surface.
5. **Bumps.** Piles are pushed apart in 12 fixed steps, larger classes first. Dropping small classes far away therefore never moves a large piece.

**One departure from the brief.** The cells' axes are not rotated. They must follow the orbit, because each lane drifts as a whole; that is what makes the motion exact for ever. The test below decides whether it shows. Wang tiles were not chosen: a tile cannot shear without tearing.

**Proof.** `norepeat.py` maps a 512 m square from above (0.5 m cells) and compares each point of the power spectrum with its surroundings. By chance alone the strongest of some 300,000 points is about 13 times its surroundings.

| Ring | Area covered | Strongest point, x surroundings | its period | At our own cell sizes | Autocorrelation beyond 60 m, highest |
|---|---|---|---|---|---|
| **Old block** | 0.811 | 298.1 | 2.1 m | - | 1.000 |
| A | 0.309 | 16.1 | 36.8 m | 3.8 | 0.077 |
| B | 0.904 | 23.6 | 95.1 m | 4.4 | 0.040 |
| C | 0.092 | 14.3 | 1.3 m | 5.9 | 0.039 |
| Division | 0.104 | 12.7 | 1.8 m | 6.5 | 0.048 |
| Uranus-like | 0.727 | 16.8 | 81.0 m | 5.9 | 0.048 |
| Rock | 0.591 | 23.2 | 95.1 m | 6.5 | 0.057 |
| Young | 0.447 | 15.3 | 2.2 m | 7.2 | 0.086 |

**No ring passes chance at its own cell sizes.** In B and Rock the strongest point (23) is a broad rise at 95 m, about two rope spacings, where the spectrum is steep; it is not one of our cell sizes. Pieces under some 12 cm are left out of these maps. An earlier run of this test was wrong and flattering: its viewer stood so high that most pieces had already been handed to the sheet. It was run again at full density, and these are those numbers. Sheets `norepeat-*.png` show map, map at 30 times contrast, spectrum and autocorrelation. `a-wide-along`, `b-wide-along`, `c-wide-along` and `a-wide-across` look along both cell axes to the horizon.

### Shapes (`swarm/shape.rs`)

Each piece is made by its causes, in order:

| Cause | Leaves |
|---|---|
| It broke | 7 to 12 unequal faces, bent, with roughness that falls by 0.57 for each halving of size (exponent 0.8, SECONDHAND for broken solids) |
| Chips flew off | up to three hollow scars |
| It wore down in slow bumps | rounded edges; large pieces more than small ones |
| Fine grains stuck to it | a real heap of small balls in two sizes, open between them, thin on fresh faces |
| Meteoroids dirtied it | darker, redder old skin and hollows; fresh faces cleaner |

| Ring | Largest | Wear | Grains | Stuff |
|---|---|---|---|---|
| A, B | 5, 3.5 m | middling | much | dirty ice |
| C, Division | 4, 5 m | more | some | dark dirty ice, unlike from piece to piece |
| Uranus-like | 5 m | more | some | charcoal, 6 % |
| Rock | 4 m | less | little | rock |
| Young | 8 m | hardly any | little | clean ice with clear faces |

Grains, wear and pile share are OURS. No camera has resolved a ring piece.

## 4. Motion

All closed forms of seed and time.

| What | Law | Size used | Basis |
|---|---|---|---|
| Shear | a lane drifts at 1.5 x orbital rate x distance | 0.2 mm/s for each metre (A ring) | DERIVED (Kepler) |
| Swing in the plane | ellipse, twice as long along the orbit | 3 m rms, 0.4 mm/s | about 1 mm/s SECONDHAND |
| Swing through the plane | sine at the vertical rate | 2.2-4.6 m rms, 0.3-0.8 mm/s | ring about 10 m thick, SECONDHAND |
| Tumbling | any axis, rate goes as 1/size | largest once an orbit (14 h), 0.2 m in about half an hour | SECONDHAND (Morishima & Salo 2006) |
| Rates | in-plane and vertical swings differ slightly by the planet's bulge | 0.3-0.8 % | DERIVED, first order in J2 |

Measured in a 60 m circle: middle speed 5 mm/s, 99 % under 17 mm/s, most of it shear.

**How ropes are born and die.** A rope is a sum of wave packets. The shear turns each packet's crests, exactly as in swing amplification (SECONDHAND: Michikoshi and others 2015; Salo). A packet starts leading and with no height, is strongest trailing at about 18 degrees, and winds up while it fades. Height and slope are zero at both ends. Four generations always overlap, so there is no common beginning, end or reset. Where packets cross, ropes join, split and knot. Spacing is 55 m in A and 46 m in B; the formula 4 pi² G S / n² gives 53 m for 40 g/cm² (DERIVED).

**How bumps stay smooth.** In a crowded rope a hair's difference sends a piece left or right of its neighbour. So bumps are worked out at fixed moments 150 s apart and blended in between. The largest jerk fell from 2.6 m to 0.09 m in 20 s. This is also a saving: a live renderer needs new bumps once in 150 s and not once a frame.

**Price.** 2.5 % of pieces in A, 3.9 % in B and 0.1 % in C sit clearly inside a neighbour (centres closer than 0.6 of the summed ball radii), usually in the thick of a rope. Pieces are allowed to touch at 0.76.

Clips run faster than life; at true speed nothing would seem to move. `drift.mp4`: 700 times (pieces near by, 9 m up). `shear.mp4`: 3,000 times (from 300 m). Both are 6 s at 960 x 600. Checked frame by frame: mean brightness steps by at most 0.4 of 255 levels a frame, and in `shear` the two sides move opposite ways while the middle stands still. Neighbouring frames match at 0.73 to 0.91 once shifted, so the change is motion and not flicker.

## 5. Directions, tilt, warp

`ringrecord.py`. A ring is a record: edges, depth, colour, dust, direction (+1 with the spin, -1 against), plane (equator, settled between equator and orbit, or free with its own tilt), oval shape, thickness, bunching. A planet has any number of them.

- **Warp.** The bulge holds a ring to the equator; the star pulls it to the orbit's plane. They balance at r_L⁵ = J2 R² a³ (M/M*) (SECONDHAND, Tremaine and others 2009), and the settled tilt i follows sin 2i = ½ (r/r_L)⁵ sin 2(tilt - i) (DERIVED). For Saturn r_L is about 36 radii (its moons push it further out), so its main rings are flat. A gas giant at 0.15 au has 3.0 radii: its outer ring bends by up to 44 degrees. That is `retro-warped`.
- **Direction does not matter for the warp:** a ring running backwards settles on the same surface.
- **Turning.** Nodes fall back and long axes move on, first order in J2. A free tilted ring 0.45 radii wide at 2.5 radii would be shredded by this in some 230 days unless something holds it together, as Uranus's rings are held.

**How long two streams last** (`python3 ringrecord.py table`, DERIVED):

| Case, near 2 Saturn radii | Depth | Impact | A piece lasts |
|---|---|---|---|
| Same plane, opposite ways, dense | 1 | 35 km/s | 0.0003 s |
| Same, A-ring edge | 0.1 | 35 km/s | 0.006 s |
| Same, thin, 1 km half thick | 0.001 | 35 km/s | 1 minute |
| Same, dust, 1,000 km half thick | 1e-6 | 35 km/s | 1.8 years |
| Crossing at 30 degrees, dense | 1 | 9 km/s | 9 hours |
| Crossing at 60 degrees, dust | 1e-6 | 18 km/s | 590 years |
| At 200 radii (Phoebe ring's depth) | 2e-8 | 3 km/s | 15 million years |

`dense-cross` is shown 5.0 hours after the second ring arrived; 40 % of each is left. Its debris has almost no orbital speed left, so it falls into the planet. How brightly the impacts glow is OURS.

| Case | Status |
|---|---|
| Faint dust ring running backwards and tilted 27 degrees | **observed** (Phoebe ring) |
| Slightly oval, slightly tilted narrow rings that turn slowly | **observed** (Uranus) |
| Dense narrow rings round small bodies, even outside the Roche limit | **observed** (Chariklo, Haumea, Quaoar) |
| Warped rock ring of a close-in giant; backwards or not | **possible**, predicted (Schlichting & Chang 2011) |
| Two thin rings at different radii running opposite ways | **possible**, none known (`two-ways`) |
| Fresh ring after a breakup (`young-debris`, 9 orbits old) | **possible**, simulated by others, never seen |
| Two dense rings crossing | **possible for hours only** |
| Pieces going both ways inside one dense ring | **impossible** beyond an instant |

## 6. Light

`swarm/light.rs`.

- **One list of lamps** (direction, width, colour), any number, as in PLANETS.md. Each gives its own shadow with the edge its disc makes. Planet, sheet and pieces read the same list. `two-suns` has a white and a red one; a test checks that suns add and that their order does not matter.
- **Real bounces.** Three bounces between pieces are traced. Rays that leave see the planet, or the ring around.
- **Toward the sun.** The skin scatters forward as well as back, so edges facing the light shine and the near faces stay dim. Light also comes through edges thinner than a few times 1 to 12 cm, by kind (OURS).
- **Night side.** In the planet's shadow (`in-shadow`) the only light is the planet's dark side, itself lit by the far ring, and a small share from distant sunlit arcs (3 %, OURS). The planet's shadow has the soft edge of the first pass (`planet_shadow`: sun's disc and air).
- **Clear ice** in fresh faces shines and glows from inside, but it is a shortcut: no ray is bent and nothing behind it is seen through it.

**Match with the sheet.** The first pass forced the pieces to the sheet's light with factors from 0.45 to 3.2, which lifted shaded faces. Now the pieces keep their own traced light close by. One number per view, fading in between 250 m and 2.5 km, closes the gap to the sheet. Ropes leave gaps, so a ring with ropes holds more ice than an even one with the same open sky: 1.14 times in A, 1.24 in B:

| Ring | g | light at 150 m | 600 m | 2 km | 6 km | open sky, 150 m to 6 km | sheet |
|---|---|---|---|---|---|---|---|
| A | 1.04 | 0.908 | 0.998 | 1.008 | 0.988 | 0.600 to 0.509 | 0.490 |
| C | 1.09 | 1.022 | 1.014 | 1.025 | 1.000 | 0.893 to 0.879 | 0.878 |
| Division | 1.15 | 0.819 | 0.999 | 1.039 | 1.003 | 0.902 to 0.879 | 0.878 |
| B | 0.94 | 0.966 | 0.967 | 0.898 | 0.982 | 0.000 to 0.000 | 0.000 |

"Light" is mean brightness over the sheet's, one direction, some dozen random places; close up it is near 1/g on purpose. From 600 m on it is within 4 %, except B at 2 km (10 % dark). Open sky in A is a little higher near by, because ropes are drawn sharper there.

**Two errors found on the way.** The rope table was handed to Rust in the wrong layout, so the far sheet was 46 % too bright; a test now guards it. And the spokes over the B ring used a formula for thin dust that grows without limit at a grazing look; it is now bounded (`scene.py`, from the first pass).

**Bands.** Shape, places and shadows do not depend on band; only reflectances and heat change.

| Band | Screen red, green, blue | What shows | Basis |
|---|---|---|---|
| Eye | as seen | cream ice | first pass |
| Near infrared | 2.0, 1.5, 1.1 um | ice turns deep blue: it swallows 1.5 and 2.0 um | PRIOR: shape of Cassini's ring spectra, not measured here |
| Thermal | 100, 50, 20 um | sunlit sides warm and blue-white, shaded sides dull gold, nothing black | cold side 65 K (PRIOR); sunlit balance 101 K (DERIVED); small fast turners even out (SECONDHAND: low heat inertia, Morishima) |

The far sheet in the thermal band has one mean temperature. Saturn's own glow is left out, so both infrared pictures look away from it.

## 7. Speed: a form for the live renderer

**Counted, never timed. Nothing here has run on a graphics card.** `python3 live.py`, screen 3024 x 1890, A, B and C rings at the views of the pictures:

| View | pieces in view | triangles | lit points | one-pixel points | layers |
|---|---|---|---|---|---|
| A, 13 m | 1.13 M | 1.30 M | 0.89 M | 0.23 M | 2.08 |
| A, 100 m | 0.48 M | 0.80 M | 0.40 M | 0.08 M | 1.08 |
| A, 1 km | 0.38 M | 0.05 M | 0.30 M | 0.08 M | 0.35 |
| A, 10 km | 0.00 M | 0.00 M | 0.00 M | 0.00 M | 0.00 |
| B, 14 m | 6.39 M | 6.67 M | 5.01 M | 1.32 M | 10.85 |
| B, 100 m | 3.19 M | 3.43 M | 2.61 M | 0.54 M | 5.36 |
| C, 60 m | 0.15 M | 0.07 M | 0.11 M | 0.03 M | 0.15 |

"Layers" is how often the drawn pieces cover the screen, one on top of another.

**Form**

| Radius on screen | Drawn as | Data |
|---|---|---|
| over 60 px | mesh, 1,280 triangles, from the piece's own seed, made in a worker when it comes near | 13 kB each, pool of 256 |
| 22 to 60 px | mesh, 320 triangles | 3 kB each, pool of 2,048 |
| 8 to 22 px | mesh, 80 triangles, bent from a ball in the vertex shader | none |
| 0.5 to 8 px | point with a ball's depth and normal | 16 bytes |
| under that | the sheet, with rope density from a map round the viewer | 256² x 2 bytes |

Relief finer than the mesh comes from a normal worked out in the shader.

**Each frame**

1. *Places:* a compute pass walks the cells in view and writes piece records, some 250 operations each (two to three times more pieces are made than seen): A up to 1.7 M pieces, 0.4 G operations.
2. *Bumps:* the last four sets are kept; one new set each 150 s of ring time, spread over many frames.
3. *Light:* once per visible pixel: a shadow-map read per sun, a bounce term from a coarse light map, a glow term: about 150 operations and 6 reads, so 0.9 G operations and 34 M reads for a full screen.

**Verdict by count** (DERIVED; counts are not timings):

- *A and C rings:* about 1.3 G operations, at most 1.3 M triangles and 1.1 M points. The first pass's cheapest form needed 24 G. 2 ms is plausible on a laptop GPU, and **not shown**.
- *B ring:* **does not fit.** 6 M points in 11 layers, 3 to 7 M triangles, nearly all hidden behind others. It needs a cut that was not built: skip cells hidden by nearer ones (a coarse depth map from the last frame), and draw only the top two or three layers. That should bring it to some 1 to 1.5 M pieces, but this is a guess.

**No pop.** Each piece has a rank. Near its size limit it shrinks to nothing at its own moment while the sheet takes over the same depth. The last 45 % of the way to the outer limit is a hand-over too. Checked in stills and by the table of section 6, **not in a flight**.

**Pictures against this form.** The pictures keep pieces down to 0.25 px (10 km: 0.35) and trace every ray. The live form above has not been drawn.

**Memory, A ring:** pieces 1.7 M x 16 B = 27 MB; bumps for pieces over a pixel, four sets, some 10 MB; meshes 10 MB; shadow map 2048² x 2 B = 8 MB for each sun.

## 8. What we must build

Paths under `photoreal/src/`. No second tree: pieces are instances and points in passes the plan already has (`planet-architecture.md`, section 3.4).

| Piece | Reference here | Missing | Cost | Depends on | Cheapest / better |
|---|---|---|---|---|---|
| Ring record | `ringrecord.py` | field in `BodyRecord` | - | planet-kinds | flat ring / tilt, warp, oval |
| Places and motion | `swarm/place.rs` | WGSL compute pass; integer hash in 32 bits | 250 operations a piece | - | no piles / piles |
| Rope map | `Wakes` | bake round the viewer | 65,000 cells x some 40 packets | - | sheet only / also moves pieces |
| Bumps | `once`, `swarm` | compute pass, grid of cells | 12 steps each 150 s | places | none / 12 steps |
| Shapes | `swarm/shape.rs` | mesh maker in a worker | some 5 ms a mesh in a worker (TARGET) | - | 64 stored meshes, turned / one per piece |
| Points | - | ball depth in the point pass | above | - | - |
| Shadows | `trace` | shadow map per sun, two cascades | 1 read a sun | light list | - |
| Bounce | `rings_render` | coarse light map of the pile | 1 read | shadow map | constant / map |
| Far ring surface | `swarm/wide.rs` | WGSL port; crossing found by a few steps | 12-20 steps a pixel for a warped ring, 1 for a flat one | record | flat / warped |
| Debris | `rings_debris` | points on closed-form orbits | some 400 operations a point | point pass | - |

**Order:** record and flat ring; rope map on the sheet; places as points; meshes near; shadow map; bumps; warp; debris.

## 9. Middle distance (`structure.py`)

As in the first pass (moon wakes, edge waves, bending wave, straw, spokes), with two changes. **Propellers** now differ: each has its own arm lengths, depth and offset, ripples beside the body, and arms that begin softly (SECONDHAND: real ones need not be symmetric). **Tall clumps** come in uneven groups, some crowded, some alone. A finer version made a comb-like pattern and was taken back.

## 10. Rounds of this pass

Pictures in `rounds/`.

| Round | Worst faults | Change |
|---|---|---|
| 0 | pieces far smaller than their contact balls; confetti of tiny bits; haze in every gap | fuller shapes; more small pieces in piles; later hand-over |
| 1 | small pieces cut to perfect balls; whole pieces white toward the Sun; smooth fog at 1 km | corners knocked off before roughening; light through edges measured in the smooth body; finer pieces kept longer |
| 2 | dark leopard spots on shaded faces | bounce rays began inside a coarser copy of the same rock: start them above it |
| 3 | worm lines on clear ice; grey floor in the B ring; planet's shadow too bright | rounded crests in the roughness; hidden layers dark; the ring round us shares our shadow |
| 4 | thermal view burnt out; camera inside a boulder | exposure; pieces give way to the lens |
| 5 | **two hard circles in the 10 km view**, where pieces and ropes simply stopped | both end in a hand-over; ropes kept as far as a pixel can show them |
| 6 | white bar at the B ring's horizon; 1 km view foggy and the far sheet 46 % too bright; tall clumps **worse** than before (a comb); night view black | spoke dust bounded; rope table fixed; pieces and sheet share light by one rule; clumps back to broad forms; exposure |

## 11. Sources of the second pass

This session's network refused arXiv, ADS, NASA, publishers and Wikipedia, for the shell and for the page reader. **No source was read in full and no photograph was opened.** *Summary*: a web search returned a summary or parts of the abstract. *Recalled*: from memory only, to be checked.

| # | Source | Known by | What we take |
|---|---|---|---|
| 1 | Salo 1992, Nature 359, 619 | summary | wakes form in A and B and not in C; pieces gather into metre-sized heaps |
| 2 | Salo, lecture slides (Kyoto) | summary | spacing 4 pi² G S / n², 10-100 m; a wake is the sum of the wakes round each piece |
| 3 | Michikoshi, Fujii, Kokubo & Salo 2015 (arXiv 1509.03933) | summary | lean of the crests 10-15 degrees by swing amplification; measured by autocorrelation |
| 4 | Michikoshi & Kokubo 2016 (1604.02987) | summary | waves are turned by the shear, grow, then wind up and fade |
| 5 | Salo & Schmidt 2014 (EPSC2014-744) | summary | lean and spacing change periodically |
| 6 | Robbins and others 2010, Icarus | summary | B ring 240-480 g/cm² at least; clumping hides mass |
| 7 | Ballouz, Richardson & Morishima 2017 (1702.04617) | summary | rough, sticky pieces let wakes and ripples exist together |
| 8 | Lehmann, Schmidt & Salo 2017 (1804.07968) | summary | the ripples are ring-shaped and long; not drawn here |
| 9 | Tiscareno and others 2010 (0911.3161) | summary | wakes as dense bars and thin gaps |
| 10 | Tiscareno and others 2019, Science 364 | summary | belts of clumpy, streaky and smooth texture with sharp borders |
| 11 | Morishima & Salo 2006, through a later abstract and a DPS 2004 abstract | summary | largest pieces turn about once an orbit; turn rate goes as 1/r |
| 12 | Ohtsuki, lecture slides | summary | small ones fast and at random, large ones slow |
| 13 | Ring dynamics reviews (1112.3305, 1606.00759) | summary | random speeds about 1 mm/s, a collision about every orbit or more often |
| 14 | Ice impact tests cited in 0904.4833 and by Bridges 1984 | summary | bounce about 0.64 at low speed; gentle impacts |
| 15 | Seiß and others 2017 (1701.04641); Seiler and others 2018 (1811.00682) | summary | Blériot's shape; propellers need not be symmetric |
| 16 | Verbiscer and others 2009; Tamayo and others 2014, 2016 (1401.6166, 1604.03119) | summary | Phoebe ring: against the spin, 27 degrees from the main rings, depth 2e-8, 80-270 Saturn radii, dark grains |
| 17 | Tremaine, Touma & Namouni 2009, through 2503.22835 and 1605.02365 | summary; balance law derived again here | the warped plane between equator and orbit |
| 18 | Schlichting & Chang 2011 (1104.3863) | summary | rock rings inside the ice line; many should be warped |
| 19 | Hyodo and others 2016 (1609.02396, 1608.03509); Leinhardt 2012 (1206.2677) | summary | a torn body gives a cloud on oval orbits that collisions settle into a thin ring |
| 20 | Irregular moons (1011.5655, 2309.02378) | summary | bodies running opposite ways meet at about 3 km/s; the fiercest collisions of all |
| 21 | French & McGhee-French 2024 (2401.04634); Nicholson | summary | Uranus's rings are oval, tilted, and turn slowly as one piece |
| 22 | Chariklo, Haumea, Quaoar (2006.03113, 2412.00853, 2510.11249) | summary | dense narrow rings near the 1:3 resonance; Haumea 70 km wide, depth 0.5; Quaoar's lies far outside the Roche limit |
| 23 | Kempf 2023; Estrada & Durisen 2023 (2305.13609); Hyodo 2025 | summary | dirt gives an exposure age of a few 100 Myr, now disputed |
| 24 | Morishima 2012, 2016 (1209.3797, 1508.07375) | summary | heat inertia 11-20 J m⁻² K⁻¹ s⁻½: the sunlit side is warm, the rest cold |
| 25 | Fracture roughness (cond-mat/0506686 and others); Domokos 2015 | summary | broken faces are self-affine, exponent about 0.8 |
| 26 | Kopf and others 2006, recursive Wang tiles | summary | any part of an endless field can be made again on demand |
| 27 | Lagae & Dutré 2005 | summary | placing whole objects procedurally without overlap |
| 28 | Cook and others 2007, stochastic simplification | summary | fewer, larger pieces far away with the same area |
| 29 | Meng 2015; Müller 2016 | summary | trace the first grain, treat the rest as a mean |
| 30 | NVIDIA asteroids demo, mesh shaders | summary | cull whole rocks, choose the level per rock |
| 31 | Zel'dovich 1970, pushing matter along a displacement field | recalled | ropes and knots from displacement instead of from noise on density |
| 32 | Star Citizen, Elite Dangerous | searched, nothing technical found | - |

The first pass's sources (colour, sizes, brightness) are listed in the history of this file on `cloud/rings-ice`.

## 12. What still gives it away

1. **Small round shadows on large pieces.** In the B and young rings, little lumps in front of big ones throw round dark spots that can still read as holes. The shadows are right; the lumps throwing them are too alike in size and too round.
2. **Small free pieces are still too regular:** pebbles of one kind, evenly strewn, most visible in `h100m` and `sun-side`.
3. **Ropes look like dimpled leather from 10 km**, not like long streaks: our packets are too short along the orbit, and they carry no light and shade of their own.
4. **Clear ice** is paint on rock: no bending of light, no cracks or bubbles inside. Close up it turns blotchy (`young-among` was moved away from such a block).
5. **The night view is speckled** (`in-shadow`): too few bounce rays, and the surface pattern is lit only by planet light.
6. **Grains of frost** are balls of two sizes; at two or three metres (`close-frost`) they look like foam or coral.
7. **A few pieces run into each other** in thick ropes (2.5 % in A, 3.9 % in B).
8. **Bumps are smooth.** Pieces slide round each other; nothing knocks, chips or sheds dust.
9. **`retro-warped`** borrows Saturn's weather with a new tint for its planet, and its ring looks like brushed metal: streaks, no clumps.
10. **`dense-cross`**: the crash lines are too straight and even, and their brightness is a guess.
11. **Saturn burns out** beside dark rings at these exposures.
12. **No photograph was opened**, so "would it pass" was judged from memory only.

**Not met from the brief:** sources read in full (the network refused every site); 2 ms, above all in the B ring; rotated cell axes (section 3 says why); a flight through the hand-over; infrared for other rings than A.

**Next pass:** a hidden-cell cut and the point form on a real GPU with timings; longer ropes checked against a published simulation picture; small pieces from the full shape at every size; bent light in clear ice.

**Downloads to ask for:** network access to `arxiv.org`, `photojournal.jpl.nasa.gov`, `pds-rings.seti.org`.
