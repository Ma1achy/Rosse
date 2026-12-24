# Dinosaurs, and lives like them elsewhere

Seven dinosaurs, a flying and a sea reptile that are not dinosaurs, three ages of an Earth-like world with a clock behind them, the day the stone fell, and six imagined kinds of which one is a thinking people. Code: `photoreal/tools/objects/dinosaurs/` (Rust, Node, Python; CPU reference, no imported models or photographs). Pictures and clips: branch `cloud/dinosaurs-images`. Sources: `dinosaurs-sources.md` (S1 to S40).

**Labels.** SEARCH: seen only in a search summary. PRIOR: from memory. DERIVED: arithmetic. MEASURED: by our own programs. OURS: our choice. **Nothing is READ**: this machine may not open papers. Check SEARCH and PRIOR numbers before building on them.

## 1. What to know first

@@FIRST@@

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

## 3. Method

1. **Record** (`records/NAME.body`): bones with measured lengths, bulk as lofts, muscles, skin gaps, horn. Metres.
2. **Grey model against measurements** (`measure.py`), judged by eyes that did not know the names.
3. **Coat** (`records/NAME.coat`): grain, folds, pigments by region (melanin, yellow, red, crystal blue), marks, horn, eyes; plumes, wings and fans of feathers. `hide.rs` turns grain into real relief no finer than a pixel.
4. **Cast** (`casts/NAME.cast`): who stands where, how fast, which joints bend, camera, place. `cast.rs` walks bodies with the gait finder of creature-generator; a planted foot moves less than 2 mm (test).
5. **Place** (`ages.ts`, `elsewhere/worlds.ts`): records for `living-places`: ground, plants, river, light.
6. Drawn by the tracer of `living-ground`, developed by `cinematic-light`. Light and sky are theirs.

`./finals.sh` and `./nears.sh` draw every finished view again from text. Same seed and time, same picture.

## 4. Bodies against measurements (MEASURED)

@@MEASURE@@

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

@@IMPACT@@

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

@@LAWS@@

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

@@COST@@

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

@@ROUNDS@@

## 14. What is still weak

@@WEAK@@
