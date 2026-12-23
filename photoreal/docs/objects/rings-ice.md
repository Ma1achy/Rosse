# Rings of ice, from orbit to single pieces

23 Dec 2026. Follows `ringed-giants.md`, which it corrects in part. Code: `photoreal/tools/objects/ringed-giants/` (`packing.py`, `pieces.py`, `nearby.py`, `structure.py`, `whitecard.py`, `iceviews.py`, `iceflight.py`). Pictures: branch `cloud/rings-ice-images`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR as in the shared rules; OURS is our choice. **Paper, agency and image sites were refused by this session's network. Nothing here is READ, and no photograph could be opened.** SECONDHAND means a web-search summary of the named source.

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

## 3. The pieces

1. **One block, one seed** (`packing.py`). 64 m square (96 m in B, C and the Division), 17,000 to 108,000 pieces. Nine tenths of the centres lie within 6 m (A), 10 m (B) and 4 m (C) from top to bottom, and the largest pieces reach some 5 m past that. All are drawn from the ring's size law. Small ones start on the skin of larger ones, then all are pushed apart until none overlaps. The tests check every pair: no overlap beyond the 12 % contact depth that the uneven skins need, and over 80 % touch a neighbour in the A ring.
2. **Presence by depth.** Every piece has a rank. It is drawn only where rank is below the local depth, and the local depth is the sheet's own table (with straw, waves and propellers) times the wakes. Neighbours have like ranks, so clumps leave whole. Shape comes from the world cell, so the block does not repeat its looks. In B, where nearly every piece is needed, an uneven top hides the repeat.
3. **Thin rings** (C, Division, young) add a second 8 m block of pieces 1.2 to 12 cm wide.
4. **Skin** (`pieces.skin`). A blunt body with large round lumps, none to four broken faces, two layers of smaller lumps, grit down to the pixel, crumbs of frost in patches. Hard rock and clean ice use more flat faces.
5. **Light.** Hard Sun with exact shadows (own pits and other pieces); one real bounce from neighbours or from the planet; later bounces as a constant that fades with depth; creases darkened; glow through thin edges; counted glints.

| | A | B | C | Division |
|---|---|---|---|---|
| Pieces (radius) | .16-5 m | .16-3.5 m | .012-3 m | .012-4 m |
| Wakes | strong | weak | none | none |
| Look | bright cream-grey, black gaps | packed, warmest, brightest | sparse, dark grey, planet behind | sparse, mid grey |

## 4. From pieces to sheet

The pieces are first thinned so that the open share seen from above equals the sheet's. Then `Place.balance` sends some 2 million test rays at the pieces, over 224 directions and 5 pixel sizes, and sets their mean light equal to the sheet's; 48 more directions remove what reading between the rows leaves. The factor is not hidden: for the A ring it runs from 0.45 to 3.2, middle 1.0. It is large only at very shallow angles, where the flat-layer formula and a real pile differ most. Which of the two is right there is not known.

`tests/handover.py`, thousands of places, 15 directions, depth held even:

| Height | A | B | C | Division | before (one place, A) |
|---|---|---|---|---|---|
| 10 m | 1.012 | 1.006 | 1.019 | 0.988 | - |
| 100 m | 0.999 | 0.986 | 1.000 | 1.001 | 1.14 |
| 1 km | 1.012 | 0.997 | 0.998 | 1.008 | about 1.1 |
| 4 km | 1.015 | 1.026 | 1.000 | 1.005 | about 1.0 |
| 8 km | 1.016 | 1.002 | 0.995 | 1.002 | 1.24 at 30 km |

So every ring is within 3 % at every height where pieces are drawn. `tests/test_ice.py` guards A, B and the Division. In the flight, mean picture brightness changes by at most 2.4 of 255 levels a frame through the hand-over. Single directions differ by 2-5 % on average and by up to 18 % at worst, part of it counting noise. Pieces give way to the sheet between pixel sizes of about 2 and 8 m, and the sheet carries the same wakes, so there is no step.

## 5. Middle distance (`structure.py`)

| Feature | Rule | Basis | Shown |
|---|---|---|---|
| Wakes | streaks 60 m apart; bright and dark with direction | above | `h1km`, `h10km` |
| Moon wakes and wavy edges | streamlines swing 3 pi x distance long, size 2.24 (mass ratio)(a/distance)² a, bunching by shear | DERIVED closed form | `edge-waves`, `pan-wakes` |
| Keeler edge height | 1 km | SECONDHAND, 0.85-1.5 km | `edge-waves` |
| Bending wave, Mimas 5:3 | 0.45 km high, some 10-30 km long | SECONDHAND, 0.4-0.8 km, about 10 km | `bending-wave` |
| Density waves | trains in the radius table, as rings and not spirals (the real pitch is far too small to see) | PRIOR | `rings-close` |
| Propellers | two arms; Bleriot 615 m, Earhart 370 m Hill radius; height 0.4 km | SECONDHAND, Tiscareno 2010 and shadow studies | `propeller` |
| Tall clumps, B edge | up to 3-4 km, shadows up to hundreds of km near equinox | SECONDHAND, JPL | `tall-clumps` |
| Spokes | 10,000 x 2,000 km, dust 0.5-2 um, depth about 0.01 (ours up to 0.05) | SECONDHAND, D'Aversa 2010 | `spokes`, `spokes-bright` |
| Straw | bunches 0.3-3 km wide, 6-9 times as long, in strong wave trains | PRIOR, Tiscareno 2019; sizes OURS | `straw` |

## 6. How others draw this

All SECONDHAND.

| Source | Method | Taken |
|---|---|---|
| Meng 2015, granular materials | blocks of packed balls, real grains near, volume far | the block and the hand-over |
| Müller 2016 | grains of many sizes to volume | size mix in one block |
| A framework for correlated matter (arXiv 1805.02651) | packed matter is not fog | measuring the pile instead of trusting the fog formula |
| Jakob 2014; Kaplanyan's stochastic glitter; Zirr & Kaplanyan 2018 | count mirrors in a pixel | counted glints |
| Deliot & Belcour 2023 (arXiv 2306.05051) | counts on a stretched grid, 1.5-5 times faster | the GPU form to use |
| Glints under wide lights (arXiv 2408.13611, 2507.02674) | light source has a size | the Sun's own disc in the count |
| Snow sparkle report, Waterloo CS-2024-02 | detect and draw snow sparkle | sparkle is sparse |
| Zeltner 2020; Loubet 2020 | trace mirror paths | not needed |
| Porco 2008; Salo & Karjalainen; Salo & French 2010 | rays through simulated piles | light depends on how full the layer is |
| NASA drawings of pieces | clumps forever forming and breaking | shapes, only as an idea |

## 7. Cost

**Counted, not timed. Nothing here has run on a GPU.** `cost.py` counts work per ray sample, shadows and bounce included; operations per item are read from the code. Worst views, A ring:

| | cells | balls | skins | operations | reads | with 16 skins baked to 32³ tables |
|---|---|---|---|---|---|---|
| 13 m up, full | 157 | 68 | 1.6 | 17,600 | 340 | 6,400 operations, 360 reads |
| 13 m up, cheap | 114 | 32 | 0.9 | 8,400 | 210 | 4,100, 225 |
| 100 m up, full | 142 | 110 | 1.2 | 17,800 | 400 | 7,400, 420 |
| 100 m up, cheap | 94 | 63 | 0.6 | 8,200 | 250 | 4,700, 260 |

At 3024 x 1890 (5.7 million pixels) and one ray a pixel, the cheap form with baked skins is about 24 G operations and 1.3 G reads a frame. **That does not meet 2 ms**; a budget of 2 ms on a laptop GPU is nearer 1 to 2 G operations in practice (PRIOR). What would:

1. **Point pass for the first hit.** The block is a fixed list. Draw its pieces as points with a true sphere depth, some 50,000 to 150,000 in view, and no first ray is marched at all. This also uses a pass the engine already has.
2. **One shadow map of the block.** The Sun hardly moves, so its shadow depths can be baked for the block: 1 read in place of some 60 cells. Pieces left out near a wake's edge then cast false shadows, unless the map holds a few depth bands by rank.
3. **Skins from a table**, 16 shapes of 32³ in 8 bits: 0.5 MB. Light from one normal and one crease read.
4. **Every ninth pixel relit each frame**, the rest carried over.

With 1 to 4: about 250 to 400 operations and 12 reads a pixel (DERIVED estimate), close to 2 ms but unproven.

*Cheap version in the reference* (`cheap=True`): no bounce ray, no pits, no light inside, at most three layers of skin. Side by side in `cost-10m`, `cost-100m`: the pits and the depth of the shadows go; colour, size and place stay. It has its own light balance, so its mean light is the same.

| Held | Size |
|---|---|
| Block, A / B / C | 17,000 / 108,000 / 53,000 pieces x 20 bytes, plus cell lists: 1.2 / 5.7 / 2.5 MB |
| Depth map round the eye | 201 x 201 x 2 bytes = 80 kB, remade every few km |
| Light balance | 5 x 2 x 7 x 16 numbers = 2 kB, remade when the Sun or the ring region changes. About 2 million rays; spread over frames or baked per region |

## 8. What we must build

Paths under `photoreal/src/`. No second tree. Pieces are one more shape in the existing march or point pass.

| Piece | Exists here | Missing | Inputs, seed | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|
| Block of pieces | `packing.py` | make on load in a worker; 1 to 5 s here in Python | ring region, seed | once | under 10 km | radius table | one block of 32 m / one a region |
| Depth map round the eye | `nearby.depth_map` | same functions in WGSL | table, structure | 40,000 texels | under 10 km | `structure.py` | radius only / full |
| First hit | `pieces.trace` | point pass with sphere depth | block, map | above | under 5 km | point pass | points / walked cells |
| Skin | `pieces.skin` | table of 16 shapes | seed | 1-8 reads | piece over 5 px | - | normal map / table and grit |
| Shadow | `pieces.meet` | block shadow map | Sun | 1-4 reads | under 1 km | block | none past 300 m / bands |
| Light balance | `Place.balance` | fit or bake by region, Sun height and pixel size | - | above | whenever pieces show | sheet's view table | one number / table |
| Wakes on the sheet | `pieces.wake` | WGSL port | seed | 3-7 noise values | 1-100 km | - | 2 / 7 |
| Middle-distance structure | `structure.form` | WGSL port; bake near the eye | seed, moons, time | up to 40 noise values; most places under 10 | under 50,000 km | radius table | edges only / all |
| Shadows of tall edges | `structure.relief` | search only near known edges | Sun height | 20-60 heights | Sun under 20 deg | above | none / all |
| Exposure for the ring | `whitecard.py` | hook to auto exposure | view | - | all | auto exposure | - |

**Order:** exposure and tint; wakes on the sheet; structure at gap edges; block and point pass; skins; shadow map; balance; glints and glow last.

## 9. Rounds

Pictures in `rounds/`.

| Round | Worst faults | Change |
|---|---|---|
| Before | mid grey-brown ring; grey crusty balls that overlap | - |
| 0-1 | popcorn; perfect balls; bright rims round shadows; a strip of flat sheet at the horizon | lumps and broken faces; light enters at an angle; the hand-over uses where the ray really ends |
| 2 | flat, misty shadows; propeller, straw and bending wave right at once; tall clumps had no shadows | real bounce rays; balance by pixel size |
| 3 | polished patches; B ring repeats every 64 m; peach colour; Sun's glare filled the sky | grit goes on after the cut; uneven top; paler tint; less lens scatter |
| 4 | **got worse:** close ice looked like veined parchment | slopes finer than light creeps are filled in; gentler grit |
| 5 | clean faces 17-75 % of the skin by mistake, so too much glitter | glints counted from face size and 2 % cover |
| 6 | sheet looked flatter than the pieces near 500 m | pieces carried out to 3-11 km |
| 7 | shaded sides still misty at full size | weaker constant light, dark creases |
| 8 | C ring repeats as rays to the horizon; spokes shone white through the dark face | each copy of the block keeps other clumps, larger and fuller block; dust on the dark side is lit only by what the ring lets through |

A trap worth knowing: Numba does not notice changes in functions called from another file, so one round showed old structure. `nearby.py` now clears such files.

## 10. What still gives it away

1. **Too many small round balls.** Loose pieces under half a metre are nearly spheres and float free in strings. Real ones are probably more ragged, and more of them stuck on.
2. **Large lumps look like plaster or cauliflower from a few metres** (`close-frost` is the weakest picture: blotchy and soft). There is no true fluff: no overhangs, no hollow between grains, one kind of lump at three sizes.
3. **Round shadow holes.** A small ball in front of a large one leaves a dark disc that reads as a hole.
4. **Pieces do not move.** They should turn slowly, drift past each other at millimetres a second and shear with the orbit. In the flight they stand still.
5. **Wakes are soft streaks of noise**, not the knotted ropes that collision simulations show; no two streaks ever join.
6. **Light balance at shallow angles** needs factors up to 3 or more. Either the flat-layer formula or our pile is wrong there.
7. **B ring open share** is 0.9-1.9 % where the sheet has 0.35 %: the block cannot be made fuller without overlaps. Seen from below it lets a little too much light through.
8. **Saturn burns out** beside the dark C ring and at high exposures. True to a camera, but it draws the eye.
9. **Toward the Sun** the pieces are too evenly bright: the balance lifts their shaded faces, where a real view would be rims and black. A faint square pattern, the block's own edges, shows near 1.5 km in the flight.
10. **Tall clumps and spokes** are too alike in outline.
11. **No photograph was opened.** Every comparison is with memory and published numbers.

**Not met from the brief:** 2 ms; fifteen sources read in full; linear picture files are not pushed (set `ROSSE_NPY=1` to save them); the cheap version was compared still, not moving, and without the 30-fold contrast.

**Next pass:** ragged small pieces from the same skin with more broken faces; three-dimensional frost by a short march through a table; wakes from a small baked simulation tile; slow turning; the point pass on a real GPU with timings.

**Downloads to ask for:** network access to `arxiv.org`, `photojournal.jpl.nasa.gov`, `pds-rings.seti.org`; Cuzzi 2002 and Poulet 2002 (Hubble colours and angle curves), Salo & French 2010, Deau 2013 part 2, Ciarniello 2019, Colwell 2006 and 2007, French & Nicholson 2000, Tiscareno 2019.

## 11. Sources

All through search summaries: Filacchione (arXiv 1203.6230, 1301.6611), Hedman 2013 (1210.4727), Miller 2023 (2311.17344), Nicholson 2008 and 2019 (1907.06980), Ciarniello 2019, Morishima 2010, Cuzzi 2002, Poulet 2002, French 2007 (PASP 119, 623), Salo & French 2010 (1007.0349), Deau 2009 and 2013 (0902.0289), Harbison 2013 (1312.2927), Zebker 1985, French & Nicholson 2000, Colwell 2006 and 2007, Esposito (EGU22-6601), Tiscareno 2010 (ApJL 718, L92) and 2019 (Science, aau1017), Hoffmann 2013 (1208.4775), Keeler-gap simulation (2403.03012), Mimas 5:3 wave (Gresh 1986; 2402.15456), D'Aversa 2010, spokes (2303.07197, 2503.23418), NASA releases PIA07559, PIA08248, PIA11142, PIA11676, PIA07619; Warren & Brandt 2008; Greenland ice light (TC 15, 1931); snow by diffuse optics (2310.20068); Meng 2015; Müller 2016; 1805.02651; Jakob 2014; Deliot & Belcour 2023 (2306.05051); 2408.13611; 2507.02674; Zeltner 2020; Loubet 2020; Waterloo CS-2024-02. PRIOR: Dones 1993.
