# Reptiles and amphibians

Lizards, snakes, frogs and their kin for Earth-like worlds, and four imagined kinds built by the same rules. Code: `photoreal/tools/objects/reptiles/` (Rust, no outside crates; CPU reference). Pictures and clips: branch `cloud/reptiles-images`. All 133 sources with what was taken: `reptiles-sources.md`.

**Labels.** SEARCH: seen only as a search summary. PRIOR: from memory. DERIVED: arithmetic. COUNTED, MEASURED: by our own programs. OURS: our choice. **Nothing is READ: this machine may not open papers or photo sites.** So no picture here was laid beside a photograph, and no outline beside a scale drawing. That is the first thing the next pass should do.

## 1. What to know first

@@FIRST@@

## 2. Additions to the shared body builder

`../body` (cloud/animals-2) grows every body here from a text record. Three things it could not do are in our crate, each small and tested, ready to be taken in:

| Addition | Where | Why |
|---|---|---|
| A long body carried along its own line | `cover.rs: carry_long`, test `loops_that_touch_do_not_tear_each_other` | The builder lays posed skin on **all** flesh near it. Loops of a coiled snake touch, so they tore each other. Here each point keeps its place beside its own line |
| A thin tail blended onto a body the builder posed | `cover.rs: carry_tail` | same fault, thin end |
| Skin at folded joints | `kit.rs: pose` | points thrown far from where their bones carry them go back; the pinched side of a joint bent far from rest is evened; single spikes are combed out |

Also of use to others: a line of bones can be laid with its roll given (`kit.rs: lay`), which a belly on the ground needs. A spine of 234 bones works as it is, but one loft may hold at most 19 cuts (the tube code keeps 80 sections), so the snake is ten lofts that overlap.

Not built: a shell joined to the ribs (the tortoise's shell is a bone loft with its own plates) and a jaw that comes apart.

## 3. How a body gets its scales

1. **Record** (`records/*.body`): bones, bulk, muscles, brow, lids, lips, in millimetres. Builder gives skin.
2. **Layout** (`scales.rs: lattice`): along a line of bones, rings at a wanted distance; round each ring a whole number of scales spaced by equal length of skin, not by angle; every second ring turned half a step for bricks, or not turned for straight rows. Large named shields are set by hand first, as places on the head.
3. **Mosaic** (`more.rs: mosaic`): where there are no rows, points thrown by area, with a size that may change from place to place.
4. **Settling** (`scales.rs: settle`): large before small; scales that sit on each other go; the rest push apart and are set back on the skin.
5. **Horn** (`scales.rs: Coat::at`): a point belongs to the scale it is nearest to *in that scale's own measure*, so big and small meet at a fair border. Height comes from plate, bead, keel, tilt toward the free edge, growth rings and a furrow of soft skin at the rim. **Leaves** (snakes) are different: they cover one another, and where several cover a point the one nearer the head is on top, because its tip is what we see.
6. **Skin** (`cover.rs: relief`): the resting skin is cut to the size of a pixel, asked for height and stuff at its *resting* place, and set on the posed skin. So scales, folds and colours move with the body, and nothing swims.
7. **Bending**: horn does not stretch. Where the skin is stretched the furrow widens and soft skin shows; where it is pressed the scales close (SEARCH: RepTile, Animal Logic keeps scales rigid for the same reason).

| Region | Rule | Count or size | Source |
|---|---|---|---|
| Lizard, back | keeled beads in bricks | about 48 round the back, 0.98 mm apart | 42 to 62 in wall lizards SEARCH; species value PRIOR |
| Lizard, belly | flat plates, straight rows | 6 rows, 2.45 mm apart | SEARCH |
| Lizard, collar | one row with a free edge | about 13 | PRIOR |
| Lizard, tail | whorls of long keeled scales | 42 at the root, one ring each 1.95 mm | PRIOR |
| Lizard, crown | shields: snout plates, frontonasal, prefrontals, frontal, supraoculars, frontoparietals, interparietal, parietals, occipital | 21 | PRIOR |
| Lizard, toes | five plates round, one ring each 0.62 mm | about 27 under toe 4 | 28 PRIOR |
| Snake, back | lance-shaped leaves, keel, 19 rows | 17 near the vent | 17 to 23 SEARCH |
| Snake, belly | one wide plate under each vertebra | 172, then 62 pairs | rule SEARCH, numbers PRIOR |
| Tortoise shell | 5 + 4 + 4 + rim plates, rings of growth | nine rings | PRIOR |
| Crocodile back | six rows of ridged bone plates | one ring each 52 mm | PRIOR |
| Crocodile head | odd cracked plates, no rows | 5 to 17 mm | cracking SEARCH (Milinkovitch 2013); we use a settled mosaic, not cracking |

## 4. Colour and light on skin

`shade.rs`. Skin holds stuff, never colour: dark pigment, yellow and red pigment, crystal cells with a share and a band, softness, roughness, thinness. One formula gives the light sent back at any wavelength: yellow layer over crystals over dark cells over pale fibre. Tests: never more light out than in; green is yellow over blue; dark skin turns pale in the near infrared.

- **Horn**: one clear layer, index 1.55, rough 0.3 to 0.45, fine lengthwise grain. Light that enters wanders 0.05 to 0.5 mm and comes out elsewhere (fit of Christensen and Burley 2015, found by short probe rays).
- **Wet skin**: a smooth film with its own shine over the rougher skin, and a deeper colour below, because light under a film is partly thrown back in.
- **Dust** lies on upper sides and in furrows. **Thin** parts (webs, sails, gills) let light through.
- **Eyes**: the ray bends at the cornea and meets a flat iris behind it, with threads, mirror grains and a pupil of the right shape.
- **Bands**: visible 610, 550, 465 nm; near infrared 850 nm; heat at 10 um from true temperatures and the Planck law. Ultraviolet, radio: no values found, marked missing.

## 5. Where they live and what they do

`habits.rs`, eight tests. No place owns a list and no hour is written down. A body's warmth is a balance: sunlight taken in, air, sky and ground against heat radiated, blown away and evaporated.

- Below its liking a lizard lies flat and square to the sun, then stands, then hunts, then goes to shade before it is too hot. If the best sun leaves it cold it stays hidden.
- A frog evaporates like open water, so it stays cooler than dry air (SEARCH), sits near water while air is damp, and calls when late-winter pools pass 5 C (SEARCH).
- Numbers per place are needs multiplied: summer warmth, cover, loose stone, distance to water. One missing need bars a kind.

@@HABITS@@

Eight poses each (`act=0..7`): lizard: basking, pressed flat, lookout on straight arms, walking, feet off hot stone, looking back, stalking, asleep. Snake: coiled two ways, loose bends, gliding, neck raised, drawn up in sham, stretched, shamming dead with the belly up. Frog: watching, pressed low, looking aside, creeping, hanging in water, kicking, leaping, coming down. A coil is not drawn: beads on a line fall, push off each other and come to rest (`coil.rs`, tested: nothing sinks in, length kept).

