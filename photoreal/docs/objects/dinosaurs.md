# Dinosaurs, and lives like them elsewhere

Seven dinosaurs, a flying and a sea reptile that are not dinosaurs, three ages of an Earth-like world with a clock behind them, the day the stone fell, and six imagined kinds of which one is a thinking people. Code: `photoreal/tools/objects/dinosaurs/` (Rust, Node, Python; CPU reference, no imported models or photographs). Pictures and clips: branch `cloud/dinosaurs-images`. Sources: `dinosaurs-sources.md` (S1 to S40).

**Labels.** SEARCH: seen only in a search summary. PRIOR: from memory. DERIVED: arithmetic. MEASURED: by our own programs. OURS: our choice. **Nothing is READ**: this machine may not open papers. Check SEARCH and PRIOR numbers before building on them.

## 1. What to know first

- A body is a text record: measured bones first, then flesh. Lengths come out within a few parts in a hundred of the published ones; masses within what is printed, except three (section 4).
- What makes a dinosaur believable is mostly what people leave out: a tail as thick as the thigh that flows into the hips, filled skull windows, lips, bellies, legs under the body, folds only where a joint bends.
- Colour is known for few of them. Every picture says under it what is known, likely and invented.
- An age is found from the clock, and a test refuses animals that never met.
- Elsewhere the laws draw first: leg bones, hearts and heat threw out three of our own first bodies.
- Nothing here runs in the engine yet. It is the reference to check the engine against.

## 2. Base, and additions to shared parts

Built on `cloud/creature-generator`: its body builder was the newest (it holds that of `cloud/animals-2` and adds webs and gaits). Merged into it: `cloud/reptiles` (scales, skin colour), `cloud/birds-2` (feathers; on conflicts the newer builder stayed), `cloud/other-peoples` (houses, settlements).

| Addition | Where | Why | Test |
|---|---|---|---|
| Lofts read off a side view: `by=edges` | `body/src/record.rs` | sections given by distance of upper and lower edge from the bone can be measured on a drawing | `outlines_read_off_a_drawing_become_sections` |
| Hard part `plate` | `body/src/parts.rs` | back plates, fins, frill bones: flat, pointed or round, with a foot in the flesh | `a_plate_stands_as_high_and_wide_as_asked_and_goes_with_its_bone` |
| Small holes in skins closed | `reptiles/src/kit.rs: mend` | thin flanks tore | `a_hole_is_closed_and_the_net_is_whole` |
| `reptiles` usable as a library | `reptiles/src/lib.rs` | its scales and skins are used here | its own |
| `step=` for land files | `animals-2/place.ts` | ground heights under a 20 m animal need a wider file | by use |

No second builder was written.

Tests run after the merges (all crates touched, plus `other-peoples` and `living-places`): all pass but three, and those three fail with the same words on the branches they came from, before anything here was changed: `body` `both_sides_mirror`, `animals-2` `feet_stand_where_they_are_told`, `feathers` `folding_is_one_smooth_motion`. The tests of `birds-2` do not build under `cargo test --release` (its crates disagree on the panic setting); `birds-2` itself is not used here, only `feathers`.

## 3. Method

1. **Record** (`records/NAME.body`): bones with measured lengths, bulk as lofts, muscles, skin gaps, horn. Metres.
2. **Grey model against measurements** (`measure.py`), judged by eyes that did not know the names.
3. **Coat** (`records/NAME.coat`): grain, folds, pigments by region (melanin, yellow, red, crystal blue), marks, horn, eyes; plumes, wings and fans of feathers. `hide.rs` turns grain into real relief no finer than a pixel.
4. **Cast** (`casts/NAME.cast`): who stands where, how fast, which joints bend, camera, place. `cast.rs` walks bodies with the gait finder of creature-generator; a planted foot moves less than 2 mm (test).
5. **Place** (`ages.ts`, `elsewhere/worlds.ts`): records for `living-places`: ground, plants, river, light.
6. Drawn by the tracer of `living-ground`, developed by `cinematic-light`. Light and sky are theirs.

`./places.sh`, then `./finals.sh` and `./nears.sh` draw every finished view again from text. Same seed and time, same picture.

## 4. Bodies against measurements (MEASURED)

| Animal | What | Published | Ours | Off | Source |
|---|---|---|---|---|---|
| tyrannosaurus | femur | 1.32 | 1.32 | -0 % | S1 |
| tyrannosaurus | tibia | 1.18 | 1.18 | +0 % | S1 with ankle |
| tyrannosaurus | head | 1.39 | 1.36 | -2 % | S2 |
| tyrannosaurus | humerus | 0.385 | 0.385 | -0 % | P |
| tyrannosaurus | mtars | 0.67 | 0.7 | +4 % | P |
| tyrannosaurus | whole length | 12.3 | 11.8 | -4 % | S1 |
| tyrannosaurus | mass, kg | 6000 to 9500 | 7790 | inside | S1 |
| brachiosaurus | humerus | 2.04 | 2.04 | -0 % | P |
| brachiosaurus | femur | 2.03 | 2.03 | -0 % | P |
| brachiosaurus | radius | 1.27 | 1.27 | +0 % | P Giraffatitan |
| brachiosaurus | tibia | 1.16 | 1.16 | -0 % | P Giraffatitan |
| brachiosaurus | mcarp | 0.63 | 0.629 | -0 % | P Giraffatitan |
| brachiosaurus | neck | 8.5 | 8.5 | +0 % | P Giraffatitan |
| brachiosaurus | whole length | 18 to 22 | 21.7 | inside | S7 |
| brachiosaurus | mass, kg | 28300 to 46900 | 28975 | inside | S7 |
| microraptor | femur | 0.086 | 0.0858 | -0 % | S16 |
| microraptor | humerus | 0.073 | 0.0731 | +0 % | P |
| microraptor | tibia | 0.112 | 0.112 | -0 % | P |
| microraptor | mtars | 0.057 | 0.0582 | +2 % | P |
| microraptor | whole length | 0.7 to 0.83 | 0.723 | inside | P |
| microraptor | mass, kg | 0.5 to 1.4 | 0.51 | inside | P |
| triceratops | thigh and shank | 1.81 | 1.86 | +3 % | S10 femur+tibia |
| triceratops | femur | 1.1 | 1.1 | +0 % | P |
| triceratops | humerus | 0.74 | 0.74 | +0 % | P |
| triceratops | whole length | 7.9 to 9 | 7.89 | -0 % | S9 |
| triceratops | mass, kg | 6100 to 12000 | 6765 | inside | S9 |
| edmontosaurus | femur | 1.15 | 1.15 | -0 % | S13 |
| edmontosaurus | tibia | 1.06 | 1.06 | -0 % | P |
| edmontosaurus | humerus | 0.6 | 0.6 | -0 % | P |
| edmontosaurus | whole length | 9 to 12 | 10.2 | inside | S13 |
| edmontosaurus | mass, kg | 4000 to 7960 | 4673 | inside | S13 |
| stegosaurus | femur | 0.87 | 0.871 | +0 % | P |
| stegosaurus | humerus | 0.46 | 0.46 | +0 % | P |
| stegosaurus | tibia | 0.54 | 0.54 | +0 % | P |
| stegosaurus | whole length | 5.6 | 5.46 | -2 % | P |
| stegosaurus | mass, kg | 1600 | 1390 | -13 % | S14 |
| borealopelta | whole length | 5.5 | 5.34 | -3 % | P |
| borealopelta | mass, kg | 1300 | 1452 | +12 % | S15 |
| quetzalcoatlus | span | 10 to 11 | 10.1 | inside | S26 |
| quetzalcoatlus | mass, kg | 200 to 250 | 181 | -10 % | S26 |
| elasmosaurus | whole length | 10.3 | 10.8 | +5 % | S27 |
| elasmosaurus | neck | 7.1 | 7.1 | -0 % | S27 |

Mass is skin volume times a share of air and lungs (`air` in the coat: .80 long-neck, .86 hunter, .95 armoured; PRIOR). Weak: *Stegosaurus*, *Borealopelta*, *Quetzalcoatlus* masses are 10 to 14 % off.

## 5. What is known, likely, invented

| Animal | Known | Likely, argued | Invented |
|---|---|---|---|
| *Tyrannosaurus* | bone lengths, 12.3 m, level tail, fine scales on patches, two fingers | lips (S3; others object), no down, 1.3 m/s easy walk (S8) | stripes, red brow |
| *Brachiosaurus* | forelegs longer, bones; lower legs and neck after *Giraffatitan* | neck held high (S24 against S25), 29 t (28 to 47) | colour |
| *Triceratops* | skull, horns, large scales with points (S22), nearly upright forelegs (S11) | horn longer than its core, herd of few | red frill, all behaviour |
| *Edmontosaurus* | crest of flesh, tail spikes, hoofs, small scales (S12) | herds; booming | stripes; nest (known from *Maiasaura*) |
| *Stegosaurus* | plates in two rows, spikes, 1.6 t | plates for show and some heat; horn sheath (S23) | red |
| *Borealopelta* | armour as it lay in life | red-brown above, pale below (S15; doubted) | eye, gait |
| *Microraptor* | four feathered limbs, black gloss (S6, S16) | glides; how it held the legs | its path through our wood |
| *Quetzalcoatlus* (no dinosaur) | skull, span near 10 m | flies (Henderson: not); fuzz | colours |
| *Elasmosaurus* (no dinosaur) | 72 neck bones, 10.3 m | neck held nearly straight; dark above | shade marks |

Nothing is shrink-wrapped: skull windows are filled, thighs join the trunk, tails carry the great pulling muscle, bellies hang.

**Growing up.** `age` moves the numbers of the record (`mod young` in *Edmontosaurus* and *Tyrannosaurus*): larger head and eyes, shorter snout, longer shanks. Hatchlings of the nest are the same record at age 0.

## 6. Ages and the clock

`clock.ts`: `sky(ma)` gives warmth, CO2, oxygen, sea level, length of day and year; `alive(ma, place)` who may be there; `wrongs` refuses a cast that never met; `stage(world)` tells where another world stands on such a road (null with `imaginedLife` off); `dying(seed)` whether and when a great stone falls; `finds` what lies in rock of an age: scraps, skeletons, trails with their speed. Tests: `clock.test.ts` (6).

| Place | Age, million years | Warmth, C | CO2, ppm | Sea over today, m | Day, h | Plants | Animals |
|---|---|---|---|---|---|---|---|
| `jurassic-plain` | 151 | 21 here | 1200 | 80 | 23.0 | conifers with scale leaves, monkey-puzzle kin, ginkgo, cycad-like, ferns, horsetails | *Brachiosaurus*, *Stegosaurus* |
| `jehol-lake` | 120 | 10 here, winters below 0 | 1000 | 100 | 23.3 | conifers, ginkgo, ferns, moss | *Microraptor* |
| `hell-creek` | 66.5 | 14 here | 750 | 90 | 23.6 | broad-leaved trees, dawn redwood, cycads, ferns; no grass | *Triceratops*, *Tyrannosaurus*, *Edmontosaurus*, *Quetzalcoatlus* |

Later the same sand is stone (`old-rock`): a skeleton weathers out beside a trail of prints whose stride tells 1.3 m/s back. Birds go on (`KINDS`).

**The day the stone fell** (`impact.py`, tests in it). Balls fly round a round Earth; the plume must stand 837 km high before Hell Creek, 3100 km off, sees it: 79 s after the blow (DERIVED).

Energy 4.9e+23 J, 1.2e+08 megatons.

| Distance, km | Hidden below the horizon, km | Plume stands above it after | Ground shakes (P; S; long waves) | First glass beads fall after | Their speed, km/s | Air wave after | What a visitor meets |
|---|---|---|---|---|---|---|---|
| 500 | 20 | 2 s | 59 s; 2 min; 2 min | 6 min | 2.2 | 26 min | light as many suns, then the ground wave; nobody should stand here |
| 1500 | 181 | 17 s | 3 min; 5 min; 7 min | 11 min | 3.6 | 78 min | sea withdraws and comes back as walls over 100 m on open coasts |
| 3100 | 837 | 79 s | 6 min; 11 min; 14 min | 17 min | 5.0 | 2.7 h | Hell Creek: the plume a second sunrise in the south-east; river water swings to and fro 10 m high; beads of glass; sky glows |
| 6000 | 4457 | 8 min | 12 min; 21 min; 28 min | 31 min | 6.5 | 5.2 h | nothing of the plume itself; the sky glows after the best part of an hour |
| 15000 | inf | never | 29 min; 52 min; 69 min | 2.8 h | 9.4 | 13.0 h | a red glow in the whole sky, then night at noon |

| Time after | Share of daylight at the ground | Change of warmth, K |
|---|---|---|
| 1 week | 0.0009 | -1 |
| 6 months | 0.004 | -15 |
| 1 year | 0.01 | -15 |
| 2 years | 0.07 | -15 |
| 4 years | 0.4 | -11 |
| 8 years | 0.9 | -6 |
| 15 years | 1 | -2 |
| 30 years | 1 | -0 |

The two pictures: from orbit at 3 minutes, 25 minutes and 4 hours; from the river at Hell Creek after two and a half minutes, before anything has shaken or fallen there. Brightness and billows of the plume are OURS; its place, height and timing follow from the law. No harm is shown.

## 7. Motion and voices

Gaits come from the shared finder; speeds from trackway and tail studies. Clips: a walk of *Tyrannosaurus* at 1.28 m/s, a herd of *Edmontosaurus* in dust at low sun, *Microraptor* running and gliding, a nest tended. Every moment is asked for by itself.

`sounds.py` writes `sounds.json`: records only. Throat as a closed pipe gives *Tyrannosaurus* 30 Hz, *Edmontosaurus* 32 Hz, *Brachiosaurus* 9 Hz (felt, not heard): LIKELY at best. The law gives the 48 Hz printed for the crest of *Parasaurolophus*. No voice is given to *Elasmosaurus*.

## 8. Elsewhere (switch `imaginedLife`, off by default)

Forty outlines came from the generator on two of its worlds: w34 (pull 5.6 m/s2, air 1.37 kg/m3, 17 C, trees 48 m) and w30 (7.0, 2.49, 34 C, still). Six stay, each for one idea:

| Kept | Seed | Idea | Why it can be |
|---|---|---|---|
| Spanneck | w34 no. 3 | eleven metres of neck lie on a third pair of legs like a bridge on a pier | long reach over bog without lifting blood: 19 kPa |
| Twintail | w34 no. 17 | two tails thrown apart to turn | weak pull gives feet little grip |
| Kilnback | w30 no. 19 | fins that are true radiators | hot still thick air; fins take a quarter off the skin's burden |
| Reedhorn | w34 no. 12 | crest of organ pipes | woods where nothing is seen past 30 m; pipes of 1.1 to 2.1 m sound 81 to 155 Hz |
| Tallwalker | outline w30 no. 23 | height without weight | hollow bones, weak pull; as tall as a heart of 45 kPa allows |
| Ossar | w34 no. 6 | long level thinkers with two strong and two fine arms | hands freed because the kin have six limbs |

The other 34 were doubles of these, of living animals, or two ideas at once. All w34 kinds share founders with six limbs: pier legs, tails and arms are the same third pair.

| Who | Mass, kg | Greatest its legs bear, kg | Blood pressure it needs, kPa (on Earth) | Head above heart, m (most at 40 kPa) | Walk, m/s; stride, m | Fastest, m/s | Heat made, W | Skin over air, K (without fins) | Dry food a day, kg | In 100 km2 |
|---|---|---|---|---|---|---|---|---|---|---|
| spanneck | 21389 | 27000 | 19 (23) | 0.9 (4.5) | 2.6; 7.6 | 5 | 15034 | 12.4 | 131.2 | 209 |
| twintail | 1264 | 3000 | 20 (25) | 1.1 (4.5) | 1.9; 4.1 | 12 | 1802 | 8.2 | 8.8 | 92 |
| kilnback | 3726 | 18000 | 13 (13) | -0.1 (3.6) | 1.9; 3.3 | 9 | 2594 | 5.9 (7.9) | 22.6 | 811 |
| reedhorn | 1014 | 2800 | 20 (24) | 1.1 (4.5) | 1.8; 3.4 | 13 | 1528 | 7.9 | 13.3 | 1642 |
| tallwalker | 10425 | 24000 | 45 (68) | 5.3 (4.5) | 3.6; 14.1 | 6 | 8769 | 11.1 | 76.5 | 358 |
| ossar | 74 | 740 | 17 (20) | 0.6 (4.5) | 1.2; 1.7 | 10 | 213 | 5.4 | 1.9 | 7347 |

(`elsewhere/laws.py`; errors of a factor of two are likely in the last two columns.) The first bodies broke these laws: legs of three were too thin, the tallwalker's neck asked 53 kPa of its heart. Legs were thickened and the neck cut by a third. The kilnback keeps its balance only as a slow grazer that sheds by night (28 C) what it stored by day.

**The Ossar.** On their world no great stone fell. A body 2.8 m long with 1.35 m of tail cannot turn in a room, so:
- *Doors and houses*: a house is a bent passage round a yard, in by one mouth and out by the other; no stairs, no dead ends, slits at the height of a sitting eye. The bend is checked against the body (test).
- *Sitting*: on their own heels, tail over a saddle. *Sleeping*: curled in bowls along the passage.
- *Tools*: two holds, a thick loop for the strong hand that bears, a thin stem for the fine hand that guides.
- *Young*: one or two, warmed in a bowl by whoever sits at the hearth; seven to a house (OURS).
- *The dead*: laid curled as they slept, over the water under trees, a stone egg in the hollow.
- *The hall of those before*: a ring walked round once. In its court stands a spanneck of an older age, its six limbs like theirs.

The settlement is grown by `other-peoples/grow.ts` from `elsewhere/ossar.json` and drawn by its `raise.ts` with four forms in `elsewhere/houses.ts`. Tests: `houses.test.ts` (4).

**Two nods** in the form of `cloud/nods` (`nods/`): *One long step*, a giant's trail that steps over a nest once; *The horn that was a thumb*, in the hall by the way out.

## 9. Bands

`near=1` colours skins at 850 nm (dark pigment turns pale, so stripes fade); `heat.py` draws the same bodies at 10 micrometres from warmth and Planck's law. The sheet of the kilnback shows all three. Weak: in the heat picture the wood is left out and the ground has one warmth.

## 10. Detail and cost

Skin is cut to one triangle a pixel wherever it stands; that is the reference, not the way the engine should go. One *Tyrannosaurus*, lens 50 degrees, 1600 by 900 (COUNTED):

| Distance, m | Triangles, M | What should draw it in the engine |
|---|---|---|
| 3 | 15.93 | posed skin of 60 thousand triangles; relief by the same function per pixel |
| 10 | 3.38 | the same |
| 30 | 0.68 | posed skin of 15 thousand; relief fades into roughness |
| 100 | 0.25 | posed skin of 4 thousand |
| 300 | 0.25 | posed skin of 1 thousand, or cards |
| 1000 | 0.25 | cards: 2 triangles |

The count never falls under .25 M here because the grown skin itself has that many: a coarser net for far bodies is missing (`body` can grow one with `fine=`).

- **Growing** a body: 2 to 90 s on one core by `fine`, once; kept as a page: 40 to 120 thousand points of 32 bytes, 1.3 to 3.8 MB for each kind; seeds change bones and coat, so a herd may share one page with bones scaled (ESTIMATE).
- **Posing**: up to 200 bones, four to a point: about 100 operations a point, 6 million for 60 thousand points.
- **Relief**: about 9 noise calls and 6 region mixes, near 900 operations a pixel covered; past 30 m none.
- **Feathers**: 7 to 20 thousand vanes at 3 m; past 20 m the sheen and edge only.
- **Memory** for a scene of three kinds: 4 to 12 MB. No timing on any graphics card was taken.

## 11. What we must build

| Piece | Have | Missing | Inputs | Cost | Needed at | Depends on |
|---|---|---|---|---|---|---|
| Body from record | `body`, `kit.rs` | run once in a worker, keep on disk | record, seed, age | 2 to 90 s on one core, once | all | none |
| Posed skin | `One::walk`, `Beast::pose` | GPU skinning by four bones and swing-twist | bones, time | 60 to 200 bones and 14 to 60 thousand points a body | to 300 m | body page |
| Fine relief | `hide.rs: high` | same function in WGSL in place of cut triangles | rest place, region, pixel size | about 9 noise calls a pixel | to 30 m | posed skin |
| Feathers | `plume.rs` | cards per tract, clumps, shells | coat lines | 7 to 20 thousand vanes at 3 m | to 20 m | posed skin |
| Herd | `cast.rs` | shared body page, own phase and tone | seed, time | 1 page for each kind | to 3 km | posed skin |
| Far body | none | 12 views by 8 phases as cards | body page | 2 triangles | past 300 m | body page |
| Clock | `clock.ts` | call from world makers | age, seed | none | always | planet records |
| Plume | `impact.py` | volume in the existing march: a dome with columns | time, place | one primitive | orbit to 6000 km | march |

Order: body page, posed skin, relief, far body, herd, feathers, plume. The engine keeps one pipeline: bodies are triangles through the hard-surface path that plants need too.

## 12. What can be remixed

- **Records**: every `.body` and `.coat` is text; `size age male cond` are sliders; a mix of two is a record (`creature-generator`). The sheet of relatives shows one designed kind, eight of its seeds and a mix.
- **Ranges that hold**: size .3 to 1.3 of a record; legs by `laws.py`; head no higher than 40 kPa allows.
- **Parts others may use**: `plate`, `by=edges`, `bones.rs` (a museum skeleton from any record), `hide.rs`, `web` and `plume` lines, `heat.py`, `clock.ts`, `impact.py`, old plants in `ages.ts`, passage houses in `houses.ts`, `label.py`.
- **One-offs**: Borealopelta's armour (laid by `scutes.py`), the hall.
- **Used from others**: body and gaits (animals-2, creature-generator), scales and skin colour (reptiles), feathers (birds-2), places and plants (living-places, living-ground), towns (other-peoples, settlements), film (cinematic-light).

## 13. Judged rounds

Fresh judges saw only the pictures, never the names or this text. Pictures: `rounds/` on the images branch; numbers missing here (1, 3, 6, 7, 9) are steps looked at by the maker alone.

| Round | Seen | What gave it away first | Mended |
|---|---|---|---|
| 2 | six dinosaurs on bare floor | all named rightly; box-like hunter's head, thick frill, pillar joints | skull outline by edges, frill from staves, legs, duck bill, armour laid in rows |
| 4 | *Microraptor*, *Quetzalcoatlus*, *Elasmosaurus* | brush-like leg wings, wing skin not to the ankle | feather lay, web to the ankle |
| 5 | three ages | herd in one lump, toy-like hunter, plated one lost in the river | casts set out by distance and bearing (`polar.py`) |
| 8 | six imagined bodies | ossar and twintail looked like men in suits and known hunters | all kin given six limbs, from which arms, tails and piers come |
| 10 | ages and the last day | plume like a lamp; glider's wing roots bare; calf a lump | billows from noise, inner feathers, ferns lower, calf clear |
| 11 | settlement and hall | group without one shared deed; front legs of the skeleton read as a mistake | the six limbs are said in the caption and the text; figures nearer |
| 12 | six imagined in place | tails like cones, mid-neck too thin, crest like tubes, all side views | tails flow from the hips, deeper bridge, tapering pipes, poses turned |
| 13 | portraits at 3 m; walk, run, herd | folds like contour lines, mouths hard to see, plates like cloth; swing too short and low, no flight in the run | folds branch and run out, deeper mouth line, calmer plates; ground share and lift now from the record |
| 14 | nine finished pictures | far trees as specks and squares; smooth bones and secondary bodies; bones lying on sand; sitting hard to read | far trees kept as real crowns to 420 m (`near`, `trees` of the place), bones sunk deeper, its words put right |

Not mended: see the next section.

## 14. What is still weak

- **No full text and no photograph could be opened.** Every source number is second hand.
- Masses of *Stegosaurus* (-13 %), *Borealopelta* (+12 %) and *Quetzalcoatlus* (-10 %) are off; its wing and the neck of *Elasmosaurus* follow summaries, not bones.
- *Microraptor*: the wing root still shows a bare upper arm from below, and the leg feathers in the run come near the ground. Vanes are too few within a metre.
- Skin is one coat with relief; no wet lips, no veins, no slack that swings. Heads of the imagined ones are plain cones close by.
- The walker keeps bodies very level: the drop of the hips over the bearing leg is less than in elephants and large birds.
- The nest clip is nearly still: she bends over the bowl and looks, but brings and turns nothing. The clips have no motion blur.
- Teeth, tongue and the inside of a mouth are not drawn.
- Two imagined kinds still lean on known ones: twintail on a two-legged hunter, tallwalker on a crane. The laws behind their numbers are good to a factor of two.
- Plants of the three ages are living kin with changed sizes; ferns of w34 are ours, only the trees are made for that world.
- Trees beyond 420 m still go over to the shared cells of `living-ground` and look speckled; nearer ones are now kept as crowns, at 5 to 7 times as many trees drawn.
- No detail levels exist yet beyond the size of a pixel; section 10 gives counts, not timings.
- The skeletons are simple: one form of vertebra, smooth skulls.
- The hall and yard show only a few of the habits of the Ossar; sleeping bowls and burials stand in the settlement but have no picture of their own.
