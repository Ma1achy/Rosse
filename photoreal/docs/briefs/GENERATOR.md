# GENERATOR: a world in, its animals out, moving

The owner, 24 December: "Could probably figure out a way to procedurally generate aliens and their bodies that would be cool? Then u just animate them with inverse kinematic on their bones."

One generator for every creature, real or imagined. Read `COMMON.md`, `CREATURES.md`, `POLISH.md`, `INSPIRATION.md`, `LIGHT.md` first.

## What exists

- `life-core` (on `cloud/aliens-2`): a genome, and an anatomy record of axes (trunk, neck, head, bear, reach, sail, hold, tail), sheets and flesh, with 36 designs written in it.
- The shared body builder (`photoreal/tools/objects/body/` on `cloud/animals-2`): one text record in; skeleton with joint ranges, muscles that keep their volume, sliding skin, landmarks out; any pose.
- The motion system (`cloud/motion`) and gaits in closed form (`gait.rs`).
- `cloud/niches`: needs, food and places.

Join these. Do not write a second one of any.

## The chain

1. **World:** gravity, air density and make-up, warmth, light and its colour, day length, water, ground, what grows. Numbers from the planet record.
2. **Way of life:** what it eats, how it finds it, what hunts it, where it sleeps, how it breeds; from the food web of that place, with energy that adds up.
3. **Family:** one body plan for a whole world or one of a few: number of limb pairs, inside or outside skeleton, where the mouth, breath and senses are, what the limbs were in the ancestor. Species of a family differ by growth, loss, fusion and new use of the same parts, never by adding parts at random.
4. **Body:** sizes from laws, not from dice: limb girth from weight and gravity, wing or float from air, surface from warmth, eye from light, gut from food, stride and beat from size. State each law and its source. Free choices that remain are drawn from a seed.
5. **Record** for the body builder; then covering and colour from the shared description, each with its cause.
6. **Taste:** the 36 designs and Earth's animals are anchors in the space of records. New ones are grown between and around them. A filter turns away what cannot stand, reach its food, breathe or cool itself, and what has a muddled outline: score the black shape for clear parts, one dominant idea, quiet elsewhere, distance from its neighbours. Learn the weights from judged sheets; keep the measure plain enough to read.

## Movement from the bones

7. **Gait is found, not authored.** From limb places, lengths, joint ranges and mass: which feet carry when, stride and frequency from size and gravity, footfalls in closed form as a function of time; then inverse kinematics from planted feet up through limbs of any number of joints, with pole and range limits, to the trunk, which sways, dips and turns to stay over its feet; spine, neck and tail follow, look and balance. No history, so that any time can be asked for.
8. Any number of legs from one or none (hop, crawl, slither, roll, swim, glide, fly, hang and swing), uneven ground, slopes, turning, speeding up, stopping, getting up and lying down, reaching for food with whatever it has. Weight must be felt: the heavy move slowly and set their feet with care.
9. Judge it hard: feet do not slide or sink (measure in millimetres), joints stay in range, the point of support holds the mass, no snapping; then a fresh judge: does it look alive, how much does it weigh?

Study how others did it, and say what you took: animation of creatures with unknown body plans in games (Hecker and others, 2008, on Spore is the well-known start), evolved creatures (Sims, 1994, and later), inverse kinematics for many joints, gait laws of real animals, muscle-driven and learned controllers as offline teachers only. Nothing neural at run time.

## Proof

- **Sheets of 64** from three worlds, unpicked, by seed: black shapes, then grey bodies, then covered. Say how many you would keep; the goal is more than half, and none that is broken. Show the bad ones.
- **Families:** 12 species of one world on one scale line with a person. Could a child name each, and see they are kin?
- **One seed, many worlds:** the same family under three gravities and two airs, with the change explained.
- **A walk line:** 12 unpicked creatures with different leg counts crossing rough ground, as a clip, with numbers for sliding.
- **Three** taken through the passes of `POLISH.md` to show that the generator's bodies can be finished.
- **Cost:** growing one body, one pose, one frame of 50 animals, on the processor and as counts for the graphics card, with levels of detail.
- A small tool: world numbers and seed in, picture and clip out, so that the engine and people can both use it.
