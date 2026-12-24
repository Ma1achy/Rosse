# Motion: one system for everything alive or loose

Code: `photoreal/tools/objects/motion/` (Rust, no packages; `motion.wasm` and `motion.ts` for TypeScript). Films: branch `cloud/motion-images`.

Labels: **SEARCH** = read only as a search summary or abstract, **PRIOR** = from memory, **DERIVED** = worked out here, **MEASURED** = measured here on our own output, **OURS** = chosen by us. No paper could be opened in full: the network of this job allowed searches but refused every page. Nothing below is labelled READ for that reason, and numbers marked PRIOR should be checked against the papers.

## 0. In short

- One set of rules walks a deer, a calf, beasts of six, eight and twelve legs, a two-legged runner, a hopper and an eight-legged ring, on Earth, on a light world and on a heavy one.
- A foot that bears weight does not move: **0.0000 mm** between frames, over rough ground, through starts, stops, turns, feeding, lying down, getting up and flight. No leg falls short of its foot in any test (0.0 mm; ten bodies, a "day" of 40 s each).
- The frame rate changes nothing: 24, 60 and 144 frames a second agree to a billionth of a metre.
- Wind, trees, grass, vines, leaves, dust, spray and stones are formulas of place and time and keep no state. Walkers keep 384 to 576 bytes (and 96 to 216 for a tail), birds 168, a fish 32.
- **Not solved:** see section 7. The most important: the walk does too little work against measured animals, nothing here has run on a graphics chip, and I judged the films by contact sheets, strips of frames and numbers, because I cannot watch a film play.

## 1. What each branch had

Read at the heads of 23 and 24 December.

| Where | What is there | Good, and kept | Moves wrong |
|---|---|---|---|
| `earth-animals`, `birds`: `animals/src/gait.rs` | Footfalls in closed form along a path; walk, trot, gallop by Froude number; bones for a deer | Feet planted by formula: **0.00 mm of slip**, as good as ours. Hoof swung in the body's own frame. Both ideas taken over | Speed is one constant: no start, stop or change of gait. Each act is its own formula, so the body cuts from one to the next. Trunk moves by cosines, not by the legs' push. Four legs only |
| same, `cast.rs` `act()` | Standing, feeding, watching; ears and tail | Rest never quite still | The same cuts |
| same, `flock.rs` | Members fly the group's path a little late | Turns run through the group as a wave | Fixed offsets: the group cannot part. A hunter swims through the fish (shown in our film) |
| same, `fish.rs`; `reef-life/swim.ts` | Body wave with the measured envelope | Envelope taken over | Strength never changes: no coast, no burst |
| `birds/src/pose.rs` | Poses for flight, landing, running off water; beats by size | Wing pose numbers: our bird speaks them | No leap for a land bird, and no path that follows from the wings' push |
| `alien-lands` `life-core/beast.ts` `pose()` | Any number of legs, two-sided | Body plan as data | Feet are a formula in the body's frame that does not know the ground; the skin is made anew for each frame, so points have no speed; one fixed duty of 0.66 |
| `alien-beasts` `life-core/move.ts` (pushed while this job ran) | Footfalls planned along a track on real ground, hoppers, rings, wheels, herds with minds | The nearest to ours, and sound. Its hoppers and rings are now in ours too | Needs the whole track beforehand. Trunk by cosines. Its herd minds (`mind.ts`) should stay and give our `Order` |
| `alien-lands` `rope.ts`, `hang.ts` | Modes of a hanging chain | Modes taken over | The swing exists, but `hang.ts` never passes a time: vines in its pictures hang still |
| `living-ground/sway.ts` | A trunk as a damped spring answered to the wind of the last seconds | The idea of a spring answered without state | 26 wind reads for each spring and moment; only ten limb springs shared by all limbs; leaves shake at fixed strength |
| `alien-seas-2` `swim.rs` | Bells, ribbons, walkers, a giant | Shapes, scaling of beat with length | The bell's shape and its way are not tied: it rises evenly whatever the pulse does. The giant's beat is half that of a whale of its length, and its hull hardly answers |
| `planet-wind` (all; `planet-weather-2` uses it as it is) | The planet's wind with gusts | Stays the source | Meant for maps on a worker, not for a hundred thousand blades |

`living-ground/clip.ts` on `alien-lands` holds an unresolved merge mark (`<<<<<<< HEAD`) and cannot run. It is not mine to change.

About "clips at 16 frames a second": the shared scripts of these branches ask for 24. The 16 came from single runs, not from code.

## 2. Sources

What each gave us. Links are those the search returned.

| # | Source | Taken | Label |
|---|---|---|---|
| 1 | Alexander and Jayes 1983, dynamic similarity | Stride 2.4 h Fr^0.34, duty 0.52 Fr^-0.14 | idea SEARCH, numbers PRIOR |
| 2 | [Hutchinson and others 2006, dynamics of large animals](https://pmc.ncbi.nlm.nih.gov/articles/PMC1571302) and [others on Froude number](https://www.nature.com/articles/srep28825) | Walk to run at like Froude number over a wide range of sizes; animals do not hold exactly to it | SEARCH |
| 3 | Wilson 1966, and [Schilling and others 2013, Walknet](https://pmc.ncbi.nlm.nih.gov/articles/PMC3755227) | A wave from back to front, a leg waits for its neighbour, the tripod is the fast end of the same rule | SEARCH |
| 4 | [Nirody 2021, panarthropod walking](https://arxiv.org/pdf/2104.01203) | One continuum of stepping, no fixed gaits | SEARCH |
| 5 | [Geyer, Seyfarth and Blickhan 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC1664632) | Springy legs explain the walk's two humps and the run's one | SEARCH |
| 6 | Alexander 1980s, force as cos - q cos 3 | Shape of a leg's push | PRIOR |
| 7 | [Heglund, Cavagna and Taylor 1982](https://cob.silverchair.com/jeb/article-pdf/97/1/41/2635668/jexbio_97_1_41.pdf); [Heglund and Cavagna 1985](https://cob.silverchair.com/jeb/article-pdf/115/1/283/2432799/jexbio_115_1_283.pdf) | Work on the middle of mass against speed. 0.478 v^1.53 is SEARCH; the external part 0.685 v + 0.072 W/kg is PRIOR and not confirmed | mixed |
| 8 | [Cheetah gallop 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8099890); [flexible trunk 2022](https://www.nature.com/articles/s41598-022-18536-7) | Little rise and pitch, much bending of the back, gathered and stretched flight | SEARCH |
| 9 | [Raibert and Hodgins 1991](https://www.cs.princeton.edu/courses/archive/spr01/cs598b/papers/raibert91.pdf) | Put the foot where the body will be in the middle of its stance | SEARCH |
| 10 | [Coros and others 2010](https://www.cs.ubc.ca/~van/papers/2010-TOG-gbwc/paper.pdf), [2011 quadrupeds](https://www.cs.ubc.ca/~van/papers/2011-TOG-quadruped/paper.pdf) | Front and back halves with their own feet | SEARCH |
| 11 | [Stahl 1967](https://scilit.net/publications/d4387cafc50c584b81d93981e89b5902) | Breaths fall as mass^-0.26 | exponent SEARCH, 53.5 a minute PRIOR |
| 12 | [Pennycuick 1996](https://cob.silverchair.com/jeb/article-pdf/199/7/1613/3391219/jexbio_199_7_1613.pdf) | f = m^3/8 g^1/2 b^-23/24 S^-1/3 rho^-3/8 | SEARCH |
| 13 | [Earls 2000](https://oa.mg/work/10.1242/jeb.203.4.725) | Legs give 80 to 90 % of take-off speed | SEARCH |
| 14 | [Bending of primary feathers 2020](https://umimpact.umt.edu/en/publications/passive-aeroelastic-deflection-of-avian-primary-feathers/) | Tips bend under load and turn part of the lift | SEARCH |
| 15 | [Ballerini 2008](https://pmc.ncbi.nlm.nih.gov/articles/PMC2234121) | Six to seven neighbours, whatever the distance | SEARCH |
| 16 | [Katz 2011](https://kops.uni-konstanz.de/entities/publication/7f02074e-bea1-4ce3-83af-0af209c47832) | Fish keep station by drawing near and holding off, and by changing speed | SEARCH |
| 17 | [Sanchez-Rodriguez 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10492801) | Beat against length, two ranges parted at 0.5 to 1 m | SEARCH |
| 18 | [Gough 2019, baleen whales](https://cob.silverchair.com/jeb/article/222/20/jeb204172/224449/Scaling-of-swimming-performance-in-baleen-whales) | Beat falls as length^-0.53, cruise near 2 m/s at every length | SEARCH |
| 19 | [Gemmell 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3816424) | A bell goes 30 % further for nothing while it opens | SEARCH |
| 20 | Videler and Hess 1984; Bainbridge 1958 | Body wave envelope; 0.7 length a beat | as in our branches |
| 21 | [Rodriguez 2008](https://hal.archives-ouvertes.fr/hal-00964552); [Theckes 2011](https://arxiv.org/pdf/1106.1283) | Limbs beat apart from the trunk; branching damps | SEARCH |
| 22 | [Py 2006](https://hal.archives-ouvertes.fr/hal-00158367), and [the later study against it](https://hal.archives-ouvertes.fr/hal-01020671) | Waves cross a crop at the size of the gust rolls. Whether plants lock the gusts to their own beat is disputed: we do not do it | SEARCH |
| 23 | [Tadrist 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6000177) | Leaves flutter in light wind at a nearly fixed beat, branches buffet in strong | SEARCH |
| 24 | [Habel 2009](https://www.cg.tuwien.ac.at/research/publications/2009/Habel_09_PGT/Habel_09_PGT-draft.pdf) | Branches bent in the vertex shader, answer to wind by frequency | SEARCH |
| 25 | [Luhar and Nepf 2016](https://www.arxiv.org/abs/1510.01237) | A limp blade goes with the water until its length stops it | SEARCH |
| 26 | [Belmonte 1998](https://doi.org/10.1103%2FPhysRevLett.81.345) | Flutter below Froude 0.67, tumbling above | SEARCH |
| 27 | Mueller 2012, hair without stretch | Lengths kept as rules, not as springs | PRIOR |

## 3. How it works

**Walkers** (`walk.rs`). An `Order` says speed, heading, hurry, feed, lie, watch. Then, 120 times a second:

1. *Speed and turn* change no faster than legs and grip allow. Outer feet must be able to step round.
2. *Gait* comes from the Froude number. Four legs walk at a quarter stride, trot, then gallop if the back bends. More legs lag by one minus the duty: that single rule gives a ripple when slow and the tripod when fast (tested).
3. *Limits of a real leg:* a foot never stays down longer than its leg can follow. Walkers then step shorter, runners leave the ground sooner. A leg cannot swing faster than its length allows. A leg about to be left behind lifts whatever its clock says.
4. *Landing place:* under the hip in the middle of the next stance, moved up to a tenth of the leg toward level ground. The foot swings in the body's frame with the speed of the ground at both ends, over the lie of the land.
5. *The trunk is a mass.* Loaded legs push it up; between pushes it falls. Pitch, roll, surge and sway come from the same pushes. That is where the hop, the flight of a gallop and the longer hang on a light world come from.
6. *The back* gathers and stretches with the distance between hind and fore feet, and bends into a turn.
7. *A step from standing* starts with the weight leaving that leg.
8. *Lying down:* front first; getting up: hind first.
9. *Neck, head, tail, belly* follow late, as springs shaken by the trunk. The neck shares one bend among its links, so it cannot kink.

**Fliers** (`fly.rs`). A wanted path asks for a force. Lift leans into turns, thrust is beaten, climb and slow flight cost more strokes. A leap from bent legs starts it; landing solves for arriving at a place, at a speed, at a time. Tips bend on a spring under the load of each stroke.

**Groups** (`group.rs`). Seven neighbours, thirty steps a second. Fear passes from one to the next. Fish go aside from the hunter's line and close behind it.

**Swimmers** (`swim.rs`). The bell is a spring that muscle closes. The water it throws out pushes it, drag stops it, and part of the ring it left is caught again as it opens. The giant's blades trail their roots, and its hull answers each round of strokes.

**Plants** (`plant.rs`, `wind.rs`). The wind near the eye is the mean plus 26 waves that ride on it. A damped spring answers each wave exactly, so the bend of any trunk, limb, vine or blade is a sum, with no memory. Beats: trunk 0.37 Hz for a 19 m oak, limbs 1.4 times that and up, leaves 3 to 6 Hz (DERIVED from the laws above).

**Loose things** (`loose.rs`) are formulas of seed and time. Cloth and threads are chains and sheets of points.

**Life in time** (`alive.rs`). Breath, blinks, gaze and ear flicks fall in slots by chance: never on a beat, never stored.

## 4. The rounds

| Round | Worst faults seen | Change |
|---|---|---|
| 1. Plain bodies on a grid | Trunk flew apart: its spring was switched on and off by each stride. Legs all lifted together | Spring always on; a leg may not break the order of its neighbours |
| 2. All plain movers | Tail tied itself in knots; cloth tore; shoal never closed; neighbouring legs crossed; tree too stiff | New chain solver that makes no energy; joined cloth; stronger pull to the group; shorter strides for many legs; leaves weigh on wood |
| 3. Real bodies, OLD beside NEW | Neck folded on itself on the way to the grass; crow stood upright in the air; herd legs 150 mm short of their feet; jelly four times too fast | One shared bend for the neck; lower climb; a harness that walks ten bodies through a day on rough ground |
| 4. The harness | Bolting from rest dragged feet up to 1.3 m; trunk pumped over hills; a foot jumped half a metre in quick turns | Reach decides, not the clock; height counted from the ground that the feet feel; stepping quickens with turning |
| 5. Looks | Feeding with the head straight down; bell closed too little | Front leans and one forefoot goes ahead; stronger pull |
| 6. The walk again | Trunk level as a tray; every stride the same; close rows of legs crossed; hoppers and rings missing | The ends of the trunk vault in turn, it rolls onto the loaded side; strides vary; two tracks; own footfall orders |
| 7. What no film showed | Hopper's tail hooked over its back; ring's feet met; hovering bird not yet at rest | Stiffer tail root; ring goes at half the speed; six more plain movers filmed |
| 8. The final films, frame by frame | Hovering bird at 8 x slower held a pose for four frames, then jumped: `run` was called one step too far, so the reading between steps was lost at any time off the 1/120 s grid. The frame-rate test had missed it. Standing bird frozen; a new bird began with half-open wings that snapped shut. Many-legged bodies began with legs short of their feet for one frame | Calls corrected, two tests that read 960 times a second; standing birds breathe and look about; a new body settles before its first frame; the crow climbs with a flatter body and tail |

## 5. Measurements

MEASURED on our own output, at 60 frames a second unless said.

| Walk of 10 s over bumps | Speed | Slip | Trunk rises | Work on the middle of mass | Measured animals |
|---|---|---|---|---|---|
| Deer, walk | 1.2 m/s | 0.000 mm | 11 mm (rump 20, withers 14, out of step) | 0.26 W/kg | 0.89 |
| Deer, trot | 3.4 m/s | 0.000 mm | 91 mm | 3.42 W/kg | 2.40 |
| Deer, gallop | 11 m/s | 0.000 mm | 134 mm | 4.81 W/kg | 7.61 |
| Six legs, 40 kg | 1.2 m/s | 0.000 mm | 49 mm | 0.35 W/kg | 0.89 |
| Eight legs, 90 kg | 1.5 m/s | 0.000 mm | 34 mm | 0.59 W/kg | 1.10 |
| Eight legs, run | 5.0 m/s | 0.000 mm | 74 mm | 3.99 W/kg | 3.50 |
| Twelve legs, 400 kg | 1.0 m/s | 0.000 mm | 9 mm | 0.15 W/kg | 0.76 |

- The law for animals (last column) is 0.685 v + 0.072 W/kg, PRIOR. The **walk does under a third of it**: our footfalls are too evenly spaced, so pushes cancel more than in life. Many-legged walks do a fifth to a half. The trot does 40 % too much. The gallop does 63 % of it.
- **Slip of drawn hooves**, skin and all: NEW 0.00 mm a frame, deepest 0.0 mm under the ground, walking, fleeing and in slow motion. OLD also 0.00 mm, deepest 0.5 mm. The herd's planted feet: 0.0000 mm, and no leg short of its foot.
- **Largest jump:** over a day on rough ground the trunk's place differs from a straight run on of its last two frames by at most 14 mm, the head's by 15 mm. The largest such step of any joint is 188 mm, a hoof that leaves the ground as the deer flees at 11 m/s (183 mm a frame). In a steady walk no joint goes more than 92 mm in one frame.
- **Repeats:** strides over soft bumps differ by 3 % (standard deviation). Real animals vary by several per cent (PRIOR).
- **Bell of 42 cm:** goes 0.13 m/s on average and between 0.06 and 0.22 within one round, so it pushes and coasts. Without the ride on its ring it goes about a fifth slower; Gemmell measured about 30 %.
- **Shoal of 200:** spreads from 0.57 to 1.80 m round a hunter that never comes nearer than 0.65 m to a fish, and is back to 0.56 m after 8 s.
- **Crow:** 4.5 beats a second, 9.0 m/s; its landing ends 6 cm from the place asked for.
- **Far form of a walker:** misses the whole mechanics by 3 % of the height (walk), 5 % (trot), 10 % (gallop), root mean square. Taken at 14 px of height it is never more than about 1 px off (`detail.mp4`).

### Films, checked frame by frame

| Film | Size, rate, frames | OLD | NEW or plain |
|---|---|---|---|
| `deer-walk` | 1920x800, 30, 360 | 2 pops (cuts between acts, 64 x the change around them), 56 frozen frames | none, none |
| `deer-flee` | 1920x800, 60, 360 | 1 pop (41 x), 10 frozen | none, none |
| `takeoff` | 1920x800, 60, 384 | none, 57 frozen | no pops, 8 frames of standing in which nothing the check can see moves |
| `fish`, `bell`, `tree`, `meadow` | 1920x800, 30, 300 to 360 | none | none |
| `sea-giant` | 1920x800, 30, 720 | none | none |
| `herd`, `herd-slow` | 1920x1000, 30, 480 and 270 | - | none |
| `deer-slow` | 1600x900, 30, 240 | - | none |
| plain: `walkers`, `bird`, `shoal`, `jelly`, `giant`, `wind`, `loose`, `detail`, `odd`, `flock`, `hover`, `weed` | 1280x720, 30 (`flock`, `hover` 60), 270 to 990 | - | no pops; `bird` has 42 still frames while it stands, since the plain body does not draw its breath |

`check.py` compares each frame with the one before, in each half. A pop is a change more than 2.5 times that of the frames around it.

## 6. Cost at 3024 x 1890

COUNTED or DERIVED. No frame rates: nothing here has run on a graphics chip. Times are for the reference code on one core of a cloud machine, in double precision.

| Thing | Near | Middle | Far |
|---|---|---|---|
| Walker | 480 B with tail; 120 steps a second (about 7 us each, 22 us for one frame's joints); 35 bones = 1.7 kB, kept twice for motion vectors; skin of about 20,000 points x 4 bones | under 14 px of height: no steps, a mark of 40 B; same bones | under 4 px: place, phase, bob |
| Shoal | 32 B a member; 30 steps a second, 7 neighbours: 0.9 ms a step for 300, 12 to 15 ms for 3000 on the CPU, so more than about 1000 belong in a compute pass with a grid | body wave by phase in the vertex shader: about 30 operations a point | place and phase |
| Bird | 168 B, 120 steps a second | 14 wing numbers and a place | phase |
| Oak, 19 m | 15,540 rods, 2,582 springs, 11,631 shoots. Direct: 2,582 x 2 x 26 = 134,000 cosines a frame. **Too many: use the maps below** | trunk and about ten limbs | one lean |
| Grass blade | 78 cosines direct; with maps 2 reads | 1 read | the map moves the light of the ground sheet |
| Bell | 56 B and 24 B a thread point | profile by phase | phase |
| Leaves, dust, spray | 0 B; about 60 to 200 operations a piece | the same | faded out |

**Wind answer maps (to build).** The answer of a spring depends on place, time and its own beat only. So fill 8 layers of 128 x 128 round the eye, one for each of 8 beats from 0.2 to 8 Hz, two numbers of 16 bits: 0.5 MB, and 0.5 MB more for the frame before. A frame needs 8 x 16,384 x 26 = 3.4 million cosines, once, for all plants. A plant then reads two layers. DERIVED, not tried.

For a view with 12 near walkers, 60 in the middle, 300 fish and a meadow: about 6 kB of walker state, 10 kB of fish, 240 kB of bones for two frames, 1 MB of wind maps.

## 7. What works, what does not

**Works, with tests:** planted feet; any number of legs, hoppers and rings; starts, stops, turns, feeding, lying, rising, flight; rough ground; other gravities; any frame rate; taking up a walk in the middle; leaps, climbs, banks and landings; shoals that part and close; bells that push and coast; trees whose limbs beat apart; gusts that cross the land; leaves that fall and lie still; dust without a seam.

**Works less well than it should:**

1. **The walk is too smooth.** The middle of a deer's trunk rises 11 mm; I expect 20 to 30 in life (PRIOR). Its two ends rise 20 and 14 mm in turn, which is what gives the walk its look. Work is under a third of the measured law.
2. **Rather regular.** Strides vary by about 3 %, from the ground and from one slow random number. No stumble, no missed step.
3. **Lying down is crude.** Legs fold by reaching for a place under the body. Knees do not touch the ground first, as a deer's do, and the trunk has no contact with the ground.
4. **Bodies do not meet.** Walkers do not avoid one another or push grass aside, and legs of one body can pass through each other or through a hanging belly. Rows of legs that stand close now walk on two tracks, which parts them at a walk; the feet of a ring still come within a few centimetres of each other.
5. **The gallop on steep ground** is only sound up to hills about the animal's own height.
6. **Wings are strokes, not aerodynamics.** The force is asked for and given; no flow is solved. Hovering ignores whether the muscle could do it.
7. **The crow's take-off** is much better than the old cut from standing to flying. Its legs trail a little out behind the tail, and feathers bend as one sheet, not each for itself. It is not yet a bird one would believe in close-up.
8. **The giant** is improved more in weight than in its fins: OLD and NEW are close at a glance.
9. **Grazing deer** hump at the withers: the neck bends down but the skin over the shoulder, which is not ours, bunches up. Bones for the shoulder blades are needed.
10. **The herd crowds.** Its members keep fixed places, and their pictures overlap; there is no keeping apart. That belongs with `mind.ts`.
11. **Gust waves in the meadow** are there in the numbers but weak to the eye at this low view; the light on bent grass, which shows them in life, is not in our plain drawing.
12. **The jelly's veils** hang like straps. They need cloth, not strips.
13. **Fish** do not see walls or plants except by a push that the caller gives.
14. **Fur, feathers and skin folds** have the means (`Chain`, `Soft`), but only tails, a belly spring and bell threads use them in the films. Ears flick and do not yet lag.
15. **Snow, weed, flock, hovering, hopper and ring** are shown as plain bodies only, not against another branch's forms. Weed blades and the fans are drawn by the film; only the stalk's and the water's motion is in the module.
16. **Starting in the middle** is close, not equal: after two strides the trunk is within 0.5 mm of the walker that never stopped, feet within 7 mm (14 at worst).

**What was not better before:** the old deer's hooves did not slide either. What the new one adds is everything between two acts, and the weight.

**For the engine to build, in order**

1. Two frames of bones for each skinned body, and motion vectors from both. Meshes must be bound once and carried, never made again for each frame as `life-core` does now.
2. `motion` as a part of `photoreal/core/`, stepped 120 times a second on a worker for near bodies.
3. The wind answer maps, filled from `planet-wind`'s mean and gust strength.
4. Vertex code for blades, limbs, leaves and the fish wave, checked against this reference to a thousandth of their size.
5. A compute pass for groups above about 1000.
6. `detail::share` wired to the one error knob.
7. Contact between bodies, ground and plants.

**For the other jobs:** `alien-beasts` can keep `mind.ts` and hand its tracks over as `Order`s. `animals`, `birds` and `life-core` can follow the three adapters in `film/src/pairs.rs`. `alien-seas-2` can take `Jelly` and `Giant` with its own shapes.
