# One light

24 December 2026, branch `cloud/one-light`. Code and tests: `photoreal/tools/one-light/`. Sheets and clips: branch `cloud/one-light-images`. Sources: `one-light-sources.md`. Labels as in `COMMON.md`; every number below is DERIVED here on a processor unless marked. **Counts are not timings: nothing ran on a graphics chip.**

## 1. The choice

**The plan of `volumes.md` keeps its shape and changes in four places.** `light_at` and `volume_light` stay the only way to ask. Behind them, one design for a lantern and a galaxy:

1. **A strong light keeps a view of its own**, by direction and distance from the light, at strength 1: how much matter and which hard thing stand between. (The plan: a share in cells of space.) Its slices lie only where that way has matter.
2. **Weak lamps are not poured into cells.** Each box of the octree holds one fixed cut through the tree of lamps, at most 32 groups, and each of its points holds how much of each group gets through. A reader sums all 32, with true directions. No chance in it.
3. **Soft light (sky, glowing matter and ground, light turned twice or more) lives in cells of space with nine numbers**, not four. This is the owner's HVIC, mended, for the light it is good at. It is found by rays gathered at each point and a few mixed rounds, all before it is shown.
4. **Each strong light's soft light is stored apart, for white light of strength 1.** Dimming, recolouring and switching off then cost a sum by weights. Moving one light redoes that light only.

- **Parameters, not modes:** bytes, numbers a cell, rays, rounds, groups in a cut, size of a view.
- **Goes:** the sweep of planes with 24 directions and lamps injected into cells. **Stays:** cells tied to places, one store for all matter, the split of beam and rest, eased matter, nesting.
- **Today's galaxy table stays,** as the galaxy's coarse level and first value. In the scene of three galaxies it is still level with the best. It cannot hold a single light, so it never has to: those have views.
- **First step, useful alone:** the view for the sun and one lamp, read by the march and by surfaces. True shadows in haze, cloud and on ground, and a lantern that moves.
- **Unsure: the price, and with it point 3.** By count a lit place costs four to five times the reads of the plan, and a solve four to twenty-eight times; `lean`, the same design with fewer rays, two to ten times and nearly as good. **Begin with `lean`.** Held to about the plan's own work the choice still wins 7 of 10 scenes, loses a little in the nebula and at dusk, and **fails in the cave** (.41 against .18): eight rays a point are too few for lava. Points 1 and 2 are sure. Point 4 works and costs memory (section 5.4). For point 3 the plan's sweep with nine numbers is the fallback, and test 2 of section 9 decides.

**In one table.** Mean error by blocks of 4 x 4 pixels, over what is seen there. The truth's own noise is in every figure. 6 MB a scene for all.

| Scene | Plan | Plan, 9 numbers | HVIC, mended | Cascades | Probes | Sampling | Lean | **Choice** | Noise |
|---|---|---|---|---|---|---|---|---|---|
| Galaxy | .014 | .014 | .009 | .022 | **.009** | .014 | **.008** | **.008** | .003 |
| Three galaxies | **.014** | **.014** | **.013** | .036 | .019 | .016 | .019 | .017 | .004 |
| Star in its nebula | .043 | .039 | .072 | .147 | .040 | .073 | **.032** | **.030** | .024 |
| Flash and echo | .419 | .370 | .494 | .531 | .406 | .356 | **.303** | **.312** | .133 |
| Lightning in cloud | .610 | .343 | .309 | .492 | .476 | .669 | **.248** | .285 | .171 |
| Storm at dusk | .079 | .089 | .142 | .301 | .048 | .315 | .057 | **.037** | .024 |
| Wood, sun, lantern | .192 | .088 | .066 | .212 | .144 | .069 | .068 | **.053** | .038 |
| Cave with lava | .177 | .194 | **.076** | .294 | .085 | .085 | .126 | **.076** | .047 |
| Town, 5,000 lamps | .288 | .289 | .209 | .398 | .536 | .164 | **.146** | **.142** | .051 |
| Harbour and ship | .163 | .153 | .159 | .216 | .233 | .126 | **.053** | .060 | .031 |
| Ringed planet, moon | .220 | .275 | .384 | .593 | .196 | .199 | .209 | **.152** | .036 |
| Deep water | .485 | .617 | .324 | .297 | .155 | **.094** | **.102** | **.098** | .064 |

Bold: the best, and all within a tenth of it. The choice or `lean` is among them in 11 of 12. With three galaxies the old table and HVIC win; HVIC is level in the cave, where no strong light shines; sampling is a shade better in deep water, at 72 rays a pixel in every frame. **The echo, thunder cloud, town and ring are not good yet by anyone** (section 6). Work was not equal here; section 4 has it at equal work.

## 2. What was asked

A light has an id, place, spectrum and size as functions of the clock; it can be added, moved, dimmed, recoloured and deleted; it acts on everything through one path; it casts true shadows when strong and near; changes show within two frames with no creeping; any moment can be asked for directly.

| Change | What is redone | Work here | Seen |
|---|---|---|---|
| Strong light dims, changes colour, goes out | the sum by weights: points x groups x 7 reads | .1 to .5 M reads, **no ray** | same frame |
| Weak lamp dims or goes out | its group's strength; its soft light with the group's next solve | direct: nothing; soft: one solve | direct same frame, soft the next |
| Strong light moves | its view (about 1.7 M reads) and its own soft light | `lean` 126 to 150 M reads in all, choice 400 to 430 M (wood, harbour) | direct same frame, soft at most one later |
| Weak lamp moves, comes, is deleted | cuts of all boxes, soft light of the lamps | up to a full solve; only the boxes near it need it (**not built**) | same |
| Matter or ground changes | everything it shades | full solve | bricks near it first |
| Clock jumps | a full solve before the picture is shown | .8 to 5.9 G reads; `lean` .3 to 2.1 | never shown half done |

**How this keeps the clock's law.** The store is a function of the scene at time T and of nothing else: no blend with earlier frames, no random picks, no order of arrival. A stored answer is used again only if a fresh solve would give the same bits. A test reaches one moment by waiting, by jumping and backwards, and compares bit for bit (`tests/choice.rs`). What may lag is work spread over two frames in flight; a settled or saved picture waits for it.

**Light that travels** (`Scene.c`). The first turn is exact: the strength is read at the time it left. For the rest, two more solves with a tiny loss for each length tell how far the light at a point has come, in the mean and in its spread; the flash is then read through a gamma law that starts at the straight way. It took the error of the echo from .47 to .31 and shows the second, dim echo that the other ways miss.

## 3. The truth (`truth.rs`)

Paths from the eye, every turn, no clamp. Matter is smooth between its grid points and the column through a cell is exact for it; hard things are a grid of distances. Lamps are found by a random walk down their tree, strong ones also by angle along the line of sight. Four parts are kept apart, and two half pictures give the noise.

Checked: matter that loses nothing vanishes under an even sky (1 %); a white ball too (1 %); one turn of a far light through a block against the formula (1 %); a lamp over flat ground (1.5 %); 15 mean lengths of forward matter against 6 of even matter (6 %); a flash is dark until its light can have arrived, and its sum over time is the steady light (4 %).

**Faults the tests found in the truth itself:** a rule for ending paths that made rare huge weights in cloud that loses nothing; steps along a distance grid that gave up on rays skimming flat water and called them hits.

**Limits:** three bands, one kind of matter a scene, no waves of light, water mirrors only on the first meeting. Samples: 96 a pixel at 320 x 180, 48 at dusk, 192 for lightning. **In the echo, thunder cloud, town and deep water 5 to 17 % of noise remains,** so small differences there mean nothing. It is our own tracer and was compared with no outside picture.

## 4. Rivals (`rivals.rs`)

| Name | What | Kinder or harsher than the real thing |
|---|---|---|
| Plan | beam shares in even cells; four numbers for the rest, 24 directions; **in galaxies today's table** (64 x 64 x 12, 192 rays) | our short version of `sky-light`: no nested blocks, no coarse correction |
| Plan, 9 numbers | the same with nine | - |
| HVIC, mended | the same rays, rounds and first gathering as the choice; boxes that halve, nine numbers for **all** light, strong ones too; lanes mended by boxes in the galaxy's own frame; solved whole, not over 40 frames | built from the job's description: the old commits could not be fetched |
| Cascades | three to four levels, 16 directions at the finest; lamps put in the direction they lie in | plain merging, without the dearer cure for rings |
| Probes | even field, four numbers, 96 rays, distances with Chebyshev's bound; strong lights by our views | no blend with old frames, so no lag |
| Sampling | 8 paths of three turns a pixel, lamps picked by pull, a filter led by what is seen | **a stand-in** for reservoirs: more samples than they shoot, no reuse between pixels |
| Choice | 32 rays a round, 6 rounds at most; the first gathering has 96, sky and glowing things 128; 32 groups | - |
| Lean | the same with 16 rays, 3 rounds, 32 and 48 | - |

**Memory was equal, work was not.** Reads to fill once, in millions; and reads for each line of sight, about 100 lit places long, before any saving:

| Scene | Plan | HVIC | Cascades | Probes | Lean | Choice | Eye: plan | Eye: choice |
|---|---|---|---|---|---|---|---|---|
| Galaxy | 1,897 | 2,318 | 46 | 4,218 | 1,944 | 5,264 | 296 | 211 |
| Three galaxies | 6,622 | 2,546 | 33 | 1,649 | 2,091 | 5,900 | 87 | 62 |
| Star in its nebula | 160 | 3,071 | 48 | 4,724 | 724 | 2,305 | 416 | 1,166 |
| Flash and echo | 142 | 2,456 | 52 | 5,786 | 1,348 | 4,030 | 204 | 670 |
| Lightning in cloud | 187 | 3,748 | 94 | 592 | 806 | 2,976 | 267 | 800 |
| Storm at dusk | 190 | 3,992 | 134 | 1,053 | 964 | 3,517 | 560 | 1,682 |
| Wood, sun, lantern | 139 | 1,430 | 53 | 443 | 436 | 1,214 | 337 | 1,012 |
| Cave with lava | 174 | 1,348 | 34 | 113 | 302 | 773 | 223 | 818 |
| Town, 5,000 lamps | 149 | 1,458 | 72 | 528 | 406 | 1,097 | 395 | 2,147 |
| Harbour and ship | 138 | 1,715 | 66 | 499 | 477 | 1,332 | 870 | 4,956 |
| Ringed planet, moon | 152 | 2,383 | 59 | 359 | 410 | 1,191 | 24 | 95 |
| Deep water | 168 | 2,749 | 88 | 779 | 644 | 2,160 | 519 | 1,778 |

**The choice with the plan's own work** (8 rays, 2 rounds, 24 for the sky; reads in millions, then error, against the plan's): star in its nebula 173, .053 against 160, .043; flash and echo 333, .362 against 142, .419; lightning in cloud 208, .286 against 187, .610; storm at dusk 248, .105 against 190, .079; wood, sun, lantern 130, .073 against 139, .192; cave with lava 98, .406 against 174, .177; town, 5,000 lamps 134, .166 against 149, .288; harbour and ship 167, .064 against 138, .163; ringed planet, moon 151, .210 against 152, .220; deep water 175, .132 against 168, .485.

Sampling stores nothing; it shoots some 72 rays a pixel **every frame**, about 400 million at 3024 x 1890.

## 5. What the parts say

Mean error, part by part. Strong: first turn of strong lights. Weak: first turn of lamps. Soft: all else.

| | Plan | HVIC | Cascades | Probes | Sampling | **Choice** | Noise |
|---|---|---|---|---|---|---|---|
| **Strong** |   |   |   |   |   |   |   |
| Star in its nebula | **.008** | .093 | .146 | .009 | .053 | .009 | .007 |
| Flash and echo | **.023** | .237 | .257 | .028 | .214 | .028 | .022 |
| Lightning in cloud | **.002** | .064 | .106 | **.002** | .010 | **.002** | .000 |
| Storm at dusk | **.003** | .135 | .257 | .005 | .013 | .005 | .001 |
| Wood, sun, lantern | **.026** | .050 | .094 | **.025** | .044 | **.025** | .023 |
| Town, 5,000 lamps | .005 | .049 | .091 | **.003** | .040 | **.003** | .001 |
| Harbour and ship | **.008** | .044 | .068 | **.008** | .040 | **.008** | .005 |
| Ringed planet, moon | .048 | .294 | .339 | .039 | .135 | **.011** | .004 |
| Deep water | .008 | .342 | .151 | **.007** | .031 | **.007** | .006 |
| **Weak** |   |   |   |   |   |   |   |
| Star in its nebula | .023 | .010 | .010 | .013 | .004 | **.002** | .001 |
| Cave with lava | .015 | .003 | .019 | .004 | .003 | **.002** | .001 |
| Town, 5,000 lamps | .272 | .133 | .215 | .215 | **.084** | **.086** | .021 |
| Harbour and ship | .126 | .110 | .134 | .173 | .080 | **.015** | .010 |
| Deep water | .433 | .089 | .075 | .103 | .016 | **.008** | .005 |
| **Soft** |   |   |   |   |   |   |   |
| Galaxy | .014 | .009 | .022 | **.009** | .014 | **.008** | .003 |
| Three galaxies | **.014** | **.013** | .036 | .019 | .016 | .017 | .004 |
| Star in its nebula | .032 | .036 | .052 | .037 | .042 | **.027** | .019 |
| Flash and echo | .415 | .348 | .353 | .402 | **.219** | .305 | .125 |
| Lightning in cloud | .611 | **.273** | .442 | .476 | .676 | **.285** | .171 |
| Storm at dusk | .078 | .040 | .071 | .046 | .313 | **.035** | .024 |
| Wood, sun, lantern | .191 | **.037** | .168 | .143 | .046 | .044 | .028 |
| Cave with lava | .172 | **.075** | .276 | .085 | .085 | **.075** | .047 |
| Town, 5,000 lamps | .110 | .082 | .158 | .350 | **.074** | .087 | .043 |
| Harbour and ship | .048 | .043 | .077 | .109 | **.033** | .059 | .025 |
| Ringed planet, moon | .199 | .111 | .273 | .188 | **.082** | .146 | .035 |
| Deep water | .121 | .180 | .271 | .100 | **.076** | .096 | .062 |

1. **Strong lights must not go into harmonics.** HVIC and cascades are 2 to 50 times worse there. This, not the grid, was HVIC's main loss; light then also reaches where it should not (sunlight at dusk 2.9 and 5.4 times too much).
2. **Views against cells for strong lights: close.** Cells are as good in the wood, the harbour and the dusk. Views win in the town (.003 against .005) and at the ring (.011 against .048), and cost a fraction when a light moves, since only that light's view is redone.
3. **The fixed cut is the clearest gain**, as the job's lead (i) said: 3 to 45 times less error than lamps poured into cells, in all five scenes with lamps. Two things made it work. The group's place must be that of a real lamp: with the mean place, which may lie in a house, the town was 20 % too dark. And 32 groups; 16 lost detail.
4. **HVIC's store is the right place for soft light, and only for that.** With our rays its soft error equals ours or beats it by 10 to 30 % (wood .037 against .044, harbour .043 against .059, ring .111 against .146): it spends all its bytes on one answer, ours are shared among an answer for each strong light. **That is the price of the key trick** (point 10). In a scene whose lights never change alone, share one answer.
5. **Nine numbers where hard things are lit by sky or lava.** Four lose a quarter of the light on a surface lit from one side: wood .144 with four, .054 with nine. Inside a galaxy it is open: at equal bytes four with more points are better for one galaxy (.008 against .009), nine for three (.013 against .017). The reference uses four there.
6. **Lead (ii), a grid tied to the disc: true, and for a plain reason.** The lane is lost in height, not along the arm. Flattening the cells from .4 to .13 of their width took the error from .011 to .008 with one galaxy, from .022 to .018 with three. The old table, which also unwinds the arms, does as well with three (.014) as the best.
7. **Boxes that halve are no better than even cells here.** At equal bytes: wood .054 against .052, cave .080 against .078, town .145 against .137, dusk .038 against .041, harbour .056 against .074. The doubled points on box edges and the steps between sizes eat the gain. The octree is needed for reach, from metres to light years; **near the eye let its bricks have one size.**
8. **Weighing points by whether they are in sight gave nothing** (.052 against .054 in the wood) and forbids the chip's own filter. Off.
9. **Wide steps are treacherous.** Rays that widen as fast as their spacing smear thin sheets and made the light the ring throws back twice too bright. A quarter of that width costs a third more reads and took the soft light at the ring from 27 % too bright to 5 %.
10. **The key trick works everywhere it was tried:** answers at strength 1 add up exactly, and a dimmed light gives the same bits as a fresh solve. Its price is memory: every strong light adds nine numbers a band to each point, so the points get fewer (point 4).

11. **Small bright spots are the trap of gathered rays.** With 32 rays a point, the few points whose ray hit the ship's mast beside its searchlight glowed as blobs in the mist. The first gathering, cast once, now has 96 rays, and a spot near a lamp counts as the mean over what the ray stands for. The blobs went, the ring fell from .22 to .15; the harbour's soft light got darker (.052 to .060 in all).

**Flicker.** Lantern walking and boat passing, five frames a sixtieth apart, second difference over brightness, 999th of 1000 blocks: plan .024 and .045, choice .019 and .043, choice with four times the bytes .019 and .043. So what moves is the light itself. Blocks of 4 pixels at 240 wide. In the finished clip of the lantern (48 frames, 640 wide): plan .129, choice .105.

**Found by the tests and mended:** boxes were first laid out finer round lamps. Then the picture depended on where a lantern had been when the store was made, against the clock's law. The layout now knows matter alone. (The trials in points 5 to 9 were run before that change; their differences stand, their last digit may not. They also had 32 rays in the first gathering.)

**Tried and dropped:** a delay with a bell curve, which lets light arrive before it can.

## 6. Where it is still wrong

| | |
|---|---|
| **Echo** | .31 against .13 of noise. Mean and spread are not enough for light that came by two clouds |
| **Thunder cloud** | .28 against .17; 11 % too bright. Six strokes share one answer; light near the stroke changes within a cell |
| **Town** | soft light 37 % too dark: houses are thinner than two cells. Worst blocks (1 in 100) as wrong as they are bright, from lamps that a box shares a group for |
| **Deep water** | soft light 31 % too dark: turns there keep strongly forward, nine numbers do not hold that |
| **Ring** | worst blocks as wrong as they are bright, on the planet's night side: few rays hit a sheet seen on edge. With the sun 3.5 degrees over the sheet everything failed, so the scene uses 15. **That case is unsolved** |
| **Three galaxies** | 6 % too bright; nine numbers would help (5.5) |
| **Harbour** | soft light 52 % too dark, though it is a small part: spots lit by a near lamp are flattened on purpose, see 5.11 |
| **Few rounds** | the mixed rounds can overshoot: with two rounds the harbour gave .48 with one layout of boxes and .07 with another, and the delays of the echo went astray with three (.57). With more rays in the first gathering that is gone (.30). Six rounds are safe here; no proof |
| Steps between boxes | visible on even surfaces when boxes of unlike size meet. Another reason for 5.7 |
| Not tried | light from far galaxies on near dust as a part by itself; it is inside the soft light of `three` |
| Not tried | matter with forward peaks for lamps groups wide as seen from near; two kinds of matter at one place |

## 7. Cost by count at 3024 x 1890

One read is one filtered fetch of four numbers.

| A lit place reads | Plan | Choice |
|---|---|---|
| Finding the cell | 0 | 2 |
| Soft light | 3 | 7 on surfaces; 3 would do in matter (**not built**) |
| Each strong light | 1 | 3 |
| Weak lamps | in the soft light | 8, and 32 sums |
| **With two strong lights** | **5** | **23** |

| A frame | Plan | Choice |
|---|---|---|
| Surfaces, one place a pixel (5.7 M) | 29 M | 131 M, 183 M sums |
| Matter, one pixel in 16, 40 places | 71 M | 329 M; 157 M with four numbers and no lamps |
| Light, at rest | 0 | under 1 M |
| Light, one lamp moving | its cells, and a sweep each time | 126 to 150 M (`lean`), 400 to 430 M |
| **At rest** | **100 M** | **290 to 460 M** |
| **Worst: a lamp moving** | 270 M | 420 to 610 M with `lean`, up to 890 M |

At 30 G reads a second (PRIOR, unproven) that is 10 to 15 ms at rest against 3. **So as written it does not fit a 60th of a second beside everything else on the M3;** it needs the savings marked, or fewer places. From outside a galaxy one read toward the eye still does, as today.

| | |
|---|---|
| Memory | 6 MB a scene here. In the engine three or four nested levels round the eye: 20 to 25 MB, against 95 MB in `sky-light.md` |
| Start | .8 to 4 G reads, 5 to 6 G for galaxies, or the old table; `lean` a third of it |
| No ray hardware, no 64 bits, no atomics needed | Rays need something to hit: a coarse map of full and empty in the octree's bricks. **The engine has none today** |
| Where it cannot run | chips without filtered half floats in 3D; anything that must answer a full solve in one frame. Phones: `lean`, 16 groups, half the points |

## 8. How it goes into the engine

| Step | What | Useful alone | Needs |
|---|---|---|---|
| **1** | `View` for the sun and strong lamps: 48 x 48 ways x 32 slices, 256 x 256 for hard things; far lights 76 x 76 x 12. Read in `light_at` by march and surfaces | yes: shadows in haze, a lantern that walks | the sun view of `modules.md` 2.4 is this; add reach for each way |
| 2 | Tree of lamps as columns of the octree; a cut a brick; what gets through | yes: towns, ships, glowing animals | map of full and empty |
| 3 | Soft light: nine numbers, bricks of one size near the eye, gathered rays, mixed rounds. In galaxies the table first | yes | 2 |
| 4 | An answer apart for each strong light; the sum by weights | makes flashes and dimming free | 3 |
| 5 | Delay and spread | echoes only | 4 |
| 6 | Four numbers in matter, read toward the eye from afar | the saving of section 7 | 3 |

Up to 8 strong lights at a place, as `modules.md` says; the next ones fall into the cut. A light that passes from strong to weak must do so by weight over distance, not by a switch: **not built or tested.** Lights that dim as one (the strokes of a flash) share one answer. That answer is a full solve (1.8 G reads for the thunder cloud) at the first stroke. The clock knows every flash beforehand, so the engine should make it ahead of time: **not built.**

`rivals.rs mixture` and `refresh` are the reference; `tests/choice.rs` holds the list of scenes with an allowed error for each. Those bounds record today's state with some room; they are no claim of quality. The ring missed the bound first guessed for it (.06 over the noise) and has .12. The engine's version is checked against the same scenes and the same bounds.

## 9. Three tests for a chip

| Test | Compare | It decides |
|---|---|---|
| 1. A full screen pass that reads 5, 11 and 23 fetches a pixel from textures laid out as above | ms at 3024 x 1890 | whether section 7 is a problem at all |
| 2. One round of gathering, 40,000 points x 32 rays, against one sweep of the plan with its 768 barriers | ms | gather or sweep for the soft light. With nine numbers the sweep's soft error is level with ours in nebula and harbour, a third more in town and deep water, twice ours in wood, cave and at dusk, for a twentieth of the reads |
| 3. One lamp moved: its view and 16 rays x 3 rounds, in one frame | under 3 ms | whether moving lights may have soft light of their own, or only their first turn |

## 10. What was not done

- **HVIC v3 and v4 themselves were not run.** Three commits named in the job are not on the remote. The rival is our reading of the description.
- **No picture was compared with a photograph.**
- Work was made equal only between the plan and the choice (section 4), not for the galaxies and not for the other rivals.
- Clips show the choice; only the lantern has the plan beside it. They have some grain at edges from one ray a pixel.
- The changed error of a lamp far from its group's place was not looked at in motion: a lamp that walks through boxes changes groups, and could step.
- The two frames for a change are by design and by count, not shown on a machine.
