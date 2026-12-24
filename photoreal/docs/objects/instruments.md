# Instruments: things that look, listen and send

Satellites, probes, telescopes and observatories, on the ground and in space, by people and by others. Branch `cloud/instruments`, pictures on `cloud/instruments-images`. Code: `photoreal/tools/objects/instruments/`.
All of it is off by default: each record names its switch, `people` or `imaginedPeople`. With both off nothing is read or drawn.

Labels: EXTRACT (seen in an extract of the source's own text, not read in full), ABSTRACT, SECONDHAND (an encyclopaedia or news page), DERIVED (worked out here), PRIOR (from memory), OURS (invented or chosen).

## 1. What is shared, and what was added to others' work

- Tracer, mesh strokes, stuffs, record reader and the peoples `harbour-city-now` and `cold-spinner` come from `cloud/space-builders`, merged in and used in place, not copied. The peoples `toll`, `thrum`, `weft`, `umbrel` are copies of the records of `cloud/other-peoples` (that branch could not be merged whole).
- Added to space-builders' files, for its owner to take in: 20 stuffs at the end of `mats.rs` (brass, speculum, oak, silvered and gilded glass, wire net, snow and others), three surface patterns in `skin.rs` (`Mesh`: a net that lets a share of rays through; `Grain`: sawn wood; `Drift`: rock with snow where it lies), and one line in `trace.rs` that lets rays through a net.
- Views follow the field names of `cloud/observe` (`Optics`, `Sensor`, `Mount`) and were run through its code, unchanged: section 6.
- New peoples, three plain records: `glim` (feel charge), `loam` (feel trembling), `fogward` (see well, under a cloud that never parts).
- `cloud/spacecraft`, `cloud/buildings` and `cloud/microlensing-surveys` were looked at. Nothing of theirs is redone: launchers, houses and survey yields are theirs.

## 2. What the sources say

Numbers used as rules or as checks. The links are in section 12.

| What | Number | Label | Used for |
|---|---|---|---|
| Greatest dish that turns: surface must be within a 16th of the wave (Ruze) | half the gain at a 15th | EXTRACT [1] | `fine`; net or panel |
| Dish frame that sags from one good bowl into another | focal ratio .40, 45 um on a 50 m dish | EXTRACT [2,3] | ribs deep at the hub |
| 39 m mirror: 798 pieces 1.4 m wide, gap 4 mm, 11.1 m hole; dome 93 m wide | | EXTRACT [4,5] | `Segments`, `house_for` |
| Five veils from 358 K to 40 K, opening outward | 21 by 14 m, 200 kW in, 23 mW through | EXTRACT, SECONDHAND [6,7] | `shades`, `veil` |
| Bowl in a crater on a far side: 350 m net in 1.3 km, 4.7 to 47 MHz | hung receiver | EXTRACT [8,9] | `crater-net` |
| Star as lens: from 548 au; a one metre eye with a disc before the star; sail craft | 650 au and more | EXTRACT [10,11] | `sun-lens-eye` |
| Flower screen: 52 m across, 24 petals of 16 m; number F = r2/(wave x distance) near 13 in one test | | EXTRACT [12,13] | `petal-shade` |
| Low craft are sunlit for one to three hours after sunset; dull light plus a flash near the mirror way; magnitudes about 3 to 6 | | EXTRACT [14,15] | `clock.rs` |
| Longest wooden telescope: 20 cm lens, 45 to 46 m; tubeless ones 52 and 64 m | | EXTRACT, SECONDHAND [16,17] | `colour_length` |
| Brick arc of 40 m radius; stone sundial of 15.15 m radius, wall 22.6 m, read to 2 s of time | | EXTRACT [18,19] | `Masonry` |
| Midsummer stones: one claim of 0.2 degrees, another finds the outer stone 1.5 degrees off | open question | EXTRACT [20,21] | `sight-avenue` asks only a quarter of a degree |
| Passage of 17 to 19 m, lit for about 17 minutes | | EXTRACT [22] | `sun-passage` |
| Arms of 4 km at 1e-9 Torr; a triangle of 10 km under ground; three craft 2.5 million km apart | | EXTRACT [23,24,25] | `long-arms`, `three-lights` |
| Tank of 50 kt with 11 000 eyes of 50 cm covering 40 % | 41 m deep | EXTRACT [26] | `eye-tank` |
| 27 bowls of 25 m on three arms of 21 km, nine on each | .2 to .04 arcsec | EXTRACT [27] | `three-arm-array` |
| Bowl in a valley: 500 m, 300 m of it lit, 4 450 panels, cabin on six cables 140 m up | | EXTRACT [28] | `valley-bowl` |
| Far probe: 3.7 m dish, 13 m magnet boom so that its own iron is not felt, three decay heaters on another boom, eyes on a turning table | | EXTRACT [29] | `ringed-probe` |
| North and south faces of a high satellite see little Sun: cold plates and heavy boxes there; dishes east and west | | EXTRACT [30] | `craft` |
| 5 m mirror at f/3.3 in a horseshoe yoke, tube of two sets of triangles | 14.5 t of ribbed glass | EXTRACT [31] | `horseshoe-mirror` |
| 1.02 m lens, 19.4 m tube, 27 m dome, floor that rises | | EXTRACT [32] | `great-lens` (ours has a stair instead of the floor) |
| Domes work up to 14 to 18 m/s and 95 % damp | | EXTRACT [33] | `roof` |
| Old rings sagged under their weight; errors 1 to 3 arc minutes | | EXTRACT [34] | rings are held to 3 m |
| 1.2 m bright-metal mirror, 12 m tube; metal gives back two thirds | | EXTRACT, SECONDHAND [35] | `ladder-mirror` |
| Snakes' heat pits: a hole nearly as wide as deep, thousands of cells, thousandths of a degree | | EXTRACT [36] | `snout-shell`, `gilt-bowl` |
| Curved concrete walls 60 to 70 m long heard aircraft along the horizon; round, not a parabola, so that one may listen off the axis | | EXTRACT [37] | `ear-wall` |
| Electric fish feel about one body length; far off the field falls as the fourth power | | EXTRACT [38] | the reach given to `glim` |
| Star of pipes 18 to 70 m wide takes 15 to 20 dB off the wind's noise | | EXTRACT [39] | `wind-star` |
| Spinning bowl of liquid at the pole of the Moon, 20 to 100 m | | ABSTRACT [40] | `spin-pool` |
| A swing turns at the sine of the latitude | | EXTRACT [41] | `turn-weight` |
| Radio sky about 25 to 33 K at 408 MHz, falling as f to the -2.55 | | EXTRACT [42] | `sky_kelvin` |

## 3. The maker

`record -> plan -> shape`. A record says what must be noticed (signal, wave, sharpness, faintness, field, aim), where it stands, who makes it, and what their hands can do. `need.rs` works out a plan of plain numbers. `ground.rs`, `space.rs` and `others.rs` grow the shape from the plan and nothing else.

What hands can do is several numbers, not an age: finest mark that can be read, error of a polished face, widest lens, widest mirror, widest thing that turns, shortest focal ratio, two glasses or one, many mirrors as one, share of light used, noise of the receiver, longest wait, watts a kilogram, air undone. Seven steps (`stone` to `far`) are starting points; a record may move any number.

Main laws, all closed forms (`need.rs`):

- Mouth: the larger of 1.22 x wave / sharpness and what the faintest thing needs against the sky.
- Without glass: length = finest mark / sharpness. One minute of arc is the eye's limit. A shadow edge is allowed 2 seconds of arc at best (PRIOR, generous).
- A single lens: focal length from its false colours, d2 / (2 V x 2.44 x wave x 5.5). 5.5 is fitted to one telescope and checked on another.
- Mirror to segments: when the mouth passes the widest blank. Array: when it passes the widest thing that turns.
- House: .62 of the tube plus half the mouth plus 1.5 m.
- Cold: wave x warmth = 1.12 mm K, then the number of veils from the Sun's strength.
- Radio: area from the noise of sky and receiver; surface a 16th of the wave, so net or panel follows.
- Craft: power from the work and the sender; cells, or decay where the Sun is under 60 W/m2; cold plates at 290 K; dish from rate and distance; magnet boom from the cube root of field.
- Sound, charge, touch and tide use the same laws with their own wave, speed and mark. A horn's area grows by the same share each metre; blades follow the tone of a rod fixed at one end.

## 4. Checked against real things

Each line is a test in `tests.rs`. The real numbers are EXTRACT unless marked.

| Need | Ours | Real | |
|---|---|---|---|
| .058 arcsec at 550 nm | 2.39 m | 2.4 m (PRIOR) | |
| .2 arcsec at 3.6 cm | 37.9 km, 27 bowls | 36.4 km (PRIOR), 27 | |
| 20 cm single lens | 44 m | 45 to 46 m | the fit |
| 21.6 cm single lens | 50 m | 52 m | not fitted |
| House for a 19.3 m lens tube | r 14.0 m | 13.7 m | |
| House for 10 m, f/1.75 | r 18.6 m | 18.5 m (PRIOR) | |
| House for 39 m, f/.93 | r 44.7 m | 46.5 m | |
| House for 5 m, f/3.3 | r 15.7 m | 20.9 m (PRIOR) | 25 % small |
| Pieces 1.4 m wide in 39 m | about 700 | 798 | our rim leaves out pieces that would stick out |
| Veils for 40 K | 5 | 5 | the fit |
| Magnet boom, 1 A m2 to .1 nT | 12.6 m | 13 m | the moment is PRIOR |
| Tank of 50 kt | 39.3 by 41.2 m | 39.3 (PRIOR) by 41 m | |
| Strings in a cubic km | 78 | 86 (PRIOR) | |
| Arms for a strain of 1e-23 | 4.0 km | 4 km | the fit |
| Probe at 9.5 au: mass and dish | 825 kg, 4.5 m | about 825 kg (PRIOR), 3.7 m | mass agrees by luck; the dish assumes 157 W heaters and 20 W sent |

Poor fits: the 5 m house, and the 20 K short-wave noise, which is a round number.

## 5. The records

58 records in 12 groups, four or more in each; `records/index.json` has a line for each on what it is good as a base for. `instruments table` prints every plan.

| Group | Records |
|---|---|
| Ancient | sight-avenue, sun-passage, shade-scale, ring-sphere |
| Brass and wood | hand-lens, mast-lens, ladder-mirror, noon-lens |
| Great domes | great-lens, horseshoe-mirror, sun-tower, great-ear |
| Today | hex-giant, hex-ten, three-arm-array, valley-bowl, long-arms, eye-tank, ice-strings, wire-field |
| Satellites and probes | weather-eye, time-bearer, word-bearer, radar-plank, flat-swarmer, ringed-probe, tube-eye, cold-mirror |
| Next hundred years | crater-net, far-wires, petal-shade, spin-pool, sun-lens-eye, three-lights |
| Far beyond | orbit-wide-ear, star-lens-fleet, sea-of-eyes, night-flower |
| By warmth (`cold-spinner`) | cold-well, gilt-bowl, silk-veils, warm-map |
| By sound (`toll`) | ear-wall, whisper-bowl, stone-conch, wind-star |
| By charge (`glim`) | pole-crown, snout-shell, charge-web, storm-crown |
| By touch (`loam`) | reed-ring, skin-pits, shake-web, plumb-hall |
| Under a shut sky (`fogward`) | moon-trough, turn-weight, cloud-kite, hiss-field |

Ideas of our own, each with its cause:

- *Cold lips.* Who sees heat is blinded by the warm ground beside the bowl. So the bowl lies in rings of walls that show it only each other's cold sides. A dome would shine; there is none.
- *The stone horn* hears one mountain. It is coiled because stone cannot hang out over 40 m, and its narrow end comes down to a seat with eight arms, for a body with no front.
- *The crown of poles* reads a storm by how the charge at each bright tip differs from its neighbour's. It needs height, not width.
- *The turning weight.* A people under a cloud that never parts could learn from a swing alone that their world turns, and so that there is something to turn in.
- *The first eye above the cloud* hangs from a bag. The bag is worked out from the load, the mirror from the wish.
- *Level water for unseen moons.* A trench 56 m long writes the pull of moons nobody has seen on two stone scales, nine times larger. OURS: the strength of the pull (5e-7 of weight) supposes nearer moons than ours.

What each cannot do is written in the plan (`short`), and a record that falls short of its own need fails a test.

## 6. To look through what one finds

`instruments views` writes one record for each: `sense`, `sharpArcsec`, `fieldDeg`, `bandM`, and for light `optics` {apertureM, focalM, obstruction, transmission, vanes, blurUm}, `sensor` {width, height, pixelUm, yield, readE, darkE, fullE} or `eye`, `mount`, `longestS`, `ownKelvin`. For radio `areaM2`, `blocked`, `noiseK`, `faintestJy`, `surfaceM`. For the others the noise in its own unit: `noisePa`, `noisePerRootHz`, `noiseVm`, `noiseT`, `noiseM`, `noiseShareOfPull`.

Proof: `look-through.ts` gives seven of them to the simulator of `cloud/observe` (commit b2763617), with its own stand-in for a bright glowing cloud and its stars. Same field of 13 arc minutes, same night; only the instrument changes. Sheet `through.png`.

- One look of a tenth of a second through the 2.8 cm brass tube brings under a thousandth of an electron of sky in a pixel: two stars and black. The 1.2 m metal mirror brings .8: the cloud is there, grainy. The 5 m with a plate for half an hour, the ten metre in 20 s and the tube in space show it smooth.
- The eye is stood in for by a sensor with a yield of 5 % and .1 s. A real eye gathers light over larger patches when it is dark, so faint clouds look better to a person than here. That belongs to `cloud/observe` (`eye.ts`).
- The star cross on the lens telescope is not ours: a lens has no vanes. It comes from the way the simulator lays out its point spread. To be told to its owner.
- Only light can be looked through today. Radio, warmth and the other senses have their numbers but no simulator.

## 7. The clock

`clock.rs`. Everything is a formula of time; nothing is remembered between frames, so any moment is reached by asking for it.

- *Craft.* Round orbits; a shell of 1 584 at 550 km, 720 at 1 200 km and 900 older ones on odd orbits, one in eighty of them seventy times larger, like a station (numbers OURS, patterns common). Lit or not from the world's own shadow. Brightness is dull light as from a ball plus the flash of a level plate whose spread is given. In the picture's evening (Sun 15.5 degrees down, 44 north) 137 stand above 6 degrees, 118 of them sunlit, the brightest at magnitude 1.4.
- *Trails.* A long exposure is the same formula summed over the time it was open: stars turn, craft draw lines. A line's light is spread over its length, so a longer exposure does not make it brighter against the sky. That is why faint craft vanish in long ones.
- *Nights.* Clear or not from the night's number; bad ones come in runs of three. Roofs open when the Sun is 3 degrees down, in four minutes, and stay shut in cloud, above 18 m/s, or above 95 % damp.
- *Bowls.* One plan of targets, each held for twenty minutes and followed as the sky turns, with one shared slew of 150 s. No bowl has its own mind. Tested to have no jump and the same bits however the moment is reached.

## 8. Light, stuffs and bands

- Sky: one turn of light summed along each ray, all later turns from a small table, for any Sun height above or below the horizon; haze before far hills; a sea of cloud marched below a summit. Against published values it is within 2.5 times after sunset: 8 lx at 6 degrees down where 3.4 is usually given (PRIOR), 180 lx at 3 degrees, .0056 at 12 degrees where .008 is given. Ozone is averaged over each colour channel, which decides how blue the blue hour is.
- Stuffs hold reflectance at eight wavelengths, no colours. Gold film, silvered glass, white paint, net and window glass all go through the same light.
- A net is a share of rays let through, 72 %, taken by a fixed rule from the ray's own bits. Up close the wires themselves would have to be drawn: not done.
- Mirrors are true: what is seen in them is traced. They do not throw sun spots on other things.
- A change of band redoes the light only; shapes and seeds stay. Sheet `bands.png`: grass bright and sky dark in the near infrared, snow dark at 1.65 um, as they should be. The thermal band is weak: the sky is a plain model of two windows, a surface's warmth comes from the light on it at that instant with no lag through the day, and cloud below the summit is missing there. So those pictures are flat, and a cold world has no proper thermal sky.

## 9. Detail and cost

`see` is the smallest size drawn, in metres: the size of a pixel where the thing stands. Rails, ribs, bolts and panel gaps below it are left out, and rounds get fewer sides. A thing under about 30 pixels should be a flat stored picture or, in space, a point of light with the magnitude of section 7; that is the engine's part.

Triangles by width on screen (operation counts, not times):

| Record | 30 px | 120 px | 480 px | 1920 px |
|---|---|---|---|---|
| sight-avenue | 2040 | 2040 | 12072 | 103560 |
| sun-passage | 19590 | 19590 | 90750 | 784590 |
| shade-scale | 4452 | 4452 | 6324 | 6564 |
| ring-sphere | 3724 | 4768 | 6832 | 21784 |
| hand-lens | 2108 | 2108 | 2108 | 2522 |
| mast-lens | 3102 | 3102 | 3102 | 3102 |
| ladder-mirror | 9760 | 9820 | 9820 | 12573 |
| noon-lens | 5792 | 6032 | 6604 | 8598 |
| great-lens | 2632 | 2632 | 3150 | 4828 |
| horseshoe-mirror | 3422 | 3895 | 4841 | 6690 |
| sun-tower | 3280 | 3280 | 6090 | 17706 |
| great-ear | 4138 | 6086 | 24742 | 38176 |
| hex-giant | 8165 | 9127 | 84314 | 176660 |
| hex-ten | 3626 | 4552 | 11619 | 26603 |
| three-arm-array | 2112 | 3368 | 12452 | 17684 |
| valley-bowl | 4772 | 4772 | 5668 | 10044 |
| long-arms | 4840 | 4840 | 4840 | 4840 |
| eye-tank | 58576 | 58576 | 2088924 | 2089848 |
| ice-strings | 227528 | 227528 | 227528 | 227528 |
| wire-field | 248 | 248 | 248 | 248 |
| weather-eye | 2344 | 2344 | 2344 | 6328 |
| time-bearer | 2078 | 2078 | 5626 | 10910 |
| word-bearer | 3400 | 4168 | 5744 | 16400 |
| radar-plank | 1460 | 1460 | 1824 | 5748 |
| flat-swarmer | 2060 | 2244 | 5012 | 12908 |
| ringed-probe | 4276 | 4676 | 5356 | 11768 |
| tube-eye | 6376 | 6376 | 6504 | 10312 |
| cold-mirror | 17861 | 18070 | 20127 | 26124 |
| crater-net | 4172 | 4172 | 5324 | 9864 |
| far-wires | 248 | 248 | 248 | 248 |
| petal-shade | 24576 | 24576 | 24576 | 24576 |
| spin-pool | 3948 | 3948 | 3948 | 6824 |
| sun-lens-eye | 4380 | 4380 | 4380 | 4380 |
| three-lights | 1944 | 2048 | 5756 | 6276 |
| orbit-wide-ear | 1180 | 2748 | 23348 | 30908 |
| star-lens-fleet | 5340 | 5340 | 5340 | 5340 |
| sea-of-eyes | 1549836 | 1549836 | 1549836 | 1549836 |
| night-flower | 27653 | 27862 | 29919 | 35040 |
| cold-well | 11312 | 11312 | 11598 | 15748 |
| gilt-bowl | 10928 | 10928 | 11498 | 15548 |
| silk-veils | 11314 | 11523 | 13561 | 19712 |
| warm-map | 2792 | 2792 | 2792 | 6860 |
| ear-wall | 12922 | 12922 | 15826 | 22756 |
| whisper-bowl | 7920 | 7920 | 8746 | 12524 |
| stone-conch | 11124 | 17312 | 32634 | 38102 |
| wind-star | 6708 | 6708 | 6708 | 6708 |
| pole-crown | 34336 | 34336 | 34336 | 34336 |
| snout-shell | 20062 | 20062 | 21302 | 25518 |
| charge-web | 19720 | 19720 | 19720 | 19720 |
| storm-crown | 227552 | 227552 | 227552 | 227552 |
| reed-ring | 28700 | 28700 | 28700 | 28700 |
| skin-pits | 18908 | 18908 | 20065 | 45114 |
| shake-web | 17800 | 17800 | 17800 | 17800 |
| plumb-hall | 13212 | 13212 | 13212 | 13212 |
| moon-trough | 8170 | 8170 | 8170 | 8170 |
| turn-weight | 14724 | 14724 | 14724 | 14724 |
| cloud-kite | 19632 | 19632 | 19632 | 19632 |
| hiss-field | 6560 | 6560 | 6560 | 6560 |

Known heavy ones: the tank's eyes and the deep strings should be placed copies of one eye, as grass and stones already are.
In the engine: triangles in the depth pass; copies for bowls, poles, blades, eyes; mirrors by a traced or screen reflection with a stored sky behind; the sky from the engine's own air. What may go first: legs of mirrors, seams, raft tubes.

## 10. What can be remixed

- *Every record*, by `mixed(a, b, t)`: numbers meet by ratio, words come from the nearer one. *Relatives*, by `relative(record, seed, far)`: every need and every limit of hands moves by up to `far` of itself; one that falls short where its parent did not is drawn again. *New ones*, by `drawn(seed)`: people, step and place first, then a need that people of that step have.
- *Which numbers hang together.* Sharpness, wave and mouth; faintness, wait and mouth; rate, distance and dish; power, cells, cold plates and mass. Move the need, never the size.
- *Parts that can be lent by name*, in `parts.add` of any record: dish, panels, dome, horn, veil, eye, petals, lens, hexes, stone. *Stuffs* change by name in `parts.swap`.
- *Makers others can call:* `kit.rs` (dish with frame, legs, hexes, raft, dome, drum, fence, flight of stairs, lattice, horn, rough stone, person), `space.rs` (stiff panels, wrapped foil, mast, decay cans, veil, petals, eye), `sky.rs`, `clock.rs`.
- *Limits.* A mix of two forms gives the shape of whichever form its numbers ask for, not half of each. A mix across senses takes the nearer one's sense. Kite, trough, wall and steerable bowl have few numbers and give near twins: see `relatives.png`.
- *Still one-offs:* the places in `scenes.rs` (summit, plain, down, shore) and the volcano's smoke and thunderhead, which are simple stand-ins for the work of the weather and fire jobs.

## Rounds and judges

Eight full-size rounds, with small trial frames between them; small copies are in `rounds/` on the pictures' branch (round 1 holds small frames for seven views, round 3 was broken off and is not kept, round 6 redrew six views). Two fresh judges, told nothing, saw rounds 4 and 7: ten pictures each.

| Round | What was wrong | What was mended |
|---|---|---|
| 1 | road of blocks, houses on table mountains, a mirror nobody could see in | road as its own strip, softer pads; the frame behind the mirror poked through the glass |
| 2 | a camera stuck in the probe's dish, ribs through its face, horn with two loose feet | frame hung lower by the height of its own chords; horn coils up, its throat comes to a seat |
| 3, 4 | black foreground at the stones, people like dolls | ground mist with shafts, cloaks |
| 4, judged | storm cut by a circle, mirror a puzzle, no scale by two alien pieces | larger bounds, a 10 m mirror with two people in helmets, their makers drawn beside the horn and the bowl |
| 5, 6 | snow in shards, flat facets on the lips | snow by the smooth face, true slopes on the lips |
| 7, judged | horn on one foot, tube under the bag without a pivot, lightning starting in the air, dark line on the horizon | legs, trunnions and yoke, bolt begins inside the cloud, no smoothing in the picture with mist |

The judges' guesses at purpose, without help:

| Alien instrument | Round 4 | Round 7 |
|---|---|---|
| stone-conch | listening to the volcano, or sounding at it | an ear trumpet for the volcano |
| pole-crown | gathering or making lightning | collector or antenna for a storm |
| cloud-kite | capsule for looking at the air | telescope above the weather |
| gilt-bowl | shelter, collector or listening device | dwelling, incubator or well: not guessed |

Both judges called every picture a computer picture. What still gives them away: figures are plain dolls; far mountains are too regular; rock and soil have little shape at one metre; stuffs are clean; the smoke is soft. The bowl of cold is the weakest: it needs to be seen in the band its makers see in, and the night of a cold world has no thermal sky model here yet.

## 11. For the engine

Nothing here touches the live renderer. To bring it in: the records as they are; `need.rs` and `clock.rs` in the engine's own sine and logarithm (they use the platform's, so equal bits are promised on one machine only until then); meshes grown in the background by `see`; one switch each for `people` and `imaginedPeople`, off, with a rarity from the people's record. Placing them on real land belongs to `cloud/settlements`: it needs of each record `place`, `house`, a flat pad and a road.

## 12. Sources

1. Design of high frequency antennas, https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/0DDFB16DBA6809EBFC7AC0E887C469D9/S0252921100013002a.pdf
2. Homologous deformations of tiltable telescopes (1967), https://adsabs.harvard.edu/pdf/1967AJ.....72...35V
3. Light-weight homologous frame for a 50 m dish, https://arxiv.org/pdf/2506.02191
4. Facts of the 39 m telescope, https://elt.eso.org/about/facts and https://elt.eso.org/mirror/M1/
5. Its dome, https://elt.eso.org/telescope/dome/
6. Five-layer sunshield, https://science.nasa.gov/mission/webb/webbs-sunshield
7. The same, https://en.wikipedia.org/wiki/James_Webb_Space_Telescope_sunshield
8. Crater radio telescope, phase 2, https://ntrs.nasa.gov/citations/20250001334
9. The same, phase 1, https://www.nasa.gov/general/lunar-crater-radio-telescope-lcrt-on-the-far-side-of-the-moon-2/
10. Imaging with the solar gravity lens, phase 2, https://ntrs.nasa.gov/citations/20250006595
11. A mission to its focal region, https://arxiv.org/pdf/2207.03005 and https://arxiv.org/abs/2107.11473
12. Report on a space telescope with a starshade, https://arxiv.org/pdf/2001.06683
13. Starshade, first principles, https://exoplanets.nasa.gov/internal_resources/2800/Kasdin_Starshade_101_final_clean.pdf
14. Dull and mirror-like brightness of low satellites, https://arxiv.org/pdf/2603.21859
15. A large array satellite's brightness, https://arxiv.org/pdf/2305.00831 and light from the lit Earth, https://web3.arxiv.org/pdf/2305.11123
16. Aerial telescopes, https://en.wikipedia.org/wiki/Aerial_telescope
17. The 45 m telescope, https://www.physics.unlv.edu/~jeffery/astro/telescope/telescope_hevelius.html
18. The arc at Samarkand, https://classics.nsu.ru/schole/assets/files/20-2-shchetnikov-2.pdf and https://arxiv.org/pdf/1804.08352
19. The great stone sundial at Jaipur, https://whc.unesco.org/document/152416 and https://jantarmantar.org/learn/observatories/instruments/samrat/index.html
20. Stonehenge as an instrument, https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/CCB40FBDB8A9A4925653906A59B4B4EC/S0003598X00000053a.pdf
21. Sunrise lines and their drift, https://pdf.arxiv.org/pdf/2211.07981 and https://journals.ed.ac.uk/lithicstudies/article/download/1920/2558
22. Midwinter light at Newgrange, https://www.nature.com/articles/337343a0.pdf
23. Vacuum needs of long interferometers, https://dcc-llo.ligo.org/public/0158/G1900136/002/Zucker_GWIFO_Vac_Req_G1900136-v2_190127a.pdf and https://ligo.caltech.edu/page/facts
24. The underground triangle, https://arxiv.org/pdf/2307.14104 and https://en.wikipedia.org/wiki/Einstein_Telescope
25. Three craft in space, https://www.esa.int/Science_Exploration/Space_Science/LISA_factsheet
26. Water tanks for neutrinos, https://www-sk.icrr.u-tokyo.ac.jp/en/hk/about/detector/ and https://arxiv.org/pdf/1805.04163
27. The three-armed array, https://science.nrao.edu/facilities/vla/docs/manuals/oss2016A/intro/overview
28. The 500 m bowl, https://arxiv.org/pdf/1105.3794 and https://arxiv.org/pdf/1903.06324
29. The far probes, https://science.nasa.gov/mission/voyager/spacecraft and https://ntrs.nasa.gov/citations/19790013187
30. Cold plates on high satellites, https://patents.google.com/patent/US8714492 and https://patents.google.com/patent/US5372183A
31. The 5 m telescope, https://sites.astro.caltech.edu/palomar/about/telescopes/hale.html and https://en.wikipedia.org/wiki/Serrurier_truss
32. The 1 m lens, https://en.wikipedia.org/wiki/Yerkes_Observatory
33. Domes and wind, https://eso.org/sci/facilities/paranal/telescopes/ut/enclosure.html and https://eso.org/sci/facilities/paranal/telescopes/ut/envspecs.html
34. Rings and quadrants, https://www.sites.hps.cam.ac.uk/starry/tychoarmill.html
35. The 40-foot telescope, https://en.wikipedia.org/wiki/40-foot_telescope and the walls of the 72-inch, https://historyireland.com/the-leviathan-of-parsonstown/
36. Heat pits of snakes, https://physicstoday.aip.org/news/neural-network-model-may-explain-the-surprisingly-good-infrared-vision-of-snakes
37. Sound mirrors, https://en.wikipedia.org/wiki/RAF_Denge and https://en.wikipedia.org/wiki/Acoustic_mirror
38. Range of electric fish, https://cob.silverchair.com/jeb/article/215/18/3266/10927/The-active-electrosensory-range-of-Gymnotus
39. Pipe stars against wind noise, https://www.ldeo.columbia.edu/res/pi/Monitoring/Doc/Srr_2002/screen/06-07.pdf
40. Liquid mirror at the Moon's pole, https://arxiv.org/abs/0806.2241
41. The turning swing, https://en.wikipedia.org/wiki/Foucault_pendulum
42. The radio sky, https://arxiv.org/pdf/1407.3583

No source was read from end to end: all were seen as extracts given by a search service. Numbers marked PRIOR were not found there.
