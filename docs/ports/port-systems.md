# Star systems in the engine

Every star has a system: suns, planets, moons, rings, belts and comets on Kepler orbits, made from a seed when one sets out for it, right at any date, and open to change. It is drawn by the body pass that was there; nothing here is a second renderer.

## What it does

| Part | Where | How |
|---|---|---|
| Record | `src/universe/systems/record.ts` | Plain numbers in metres, kilograms, seconds. One star or up to six in nested pairs; planets round a star or a close pair |
| From a seed | `make.ts`, `bodies.ts` | Rules of `cloud/planet-discs-3` (giants, tight families, loose rocky worlds, ice beyond the snow line, moons from discs, impacts and capture) and of `cloud/many-suns` (how many stars, how wide). About 0.5 ms a system |
| What lasts | `stable.ts` | Holman and Wiegert 1999, Mardling and Aarseth 2001, spacing in Hill radii, and Laskar and Petit 2017 for the swings planets can ever get. Asked when a system is made, never later |
| Positions | `orbit.ts` | Closed forms of `clock.ts`. Phases in whole numbers, so a date a billion years off is as exact as today. The planet's equator is the plane its moons keep to; a locked moon keeps one face to it |
| Picture | `src/photometric/body/system.ts` | The record as spheres for one moment and one eye. Eclipses, transits, phases and shadows come from the light law that was there |
| Rings | `body/ring.ts`, `ring.wgsl` | A flat sheet with its depth by radius in a texture: single scattering and an estimate of the rest, lit and unlit side, the planet's shadow on it and its shadow on the planet, own heat |
| Session | `src/session/star-system.ts` | Holds the one system a session is at; picks stars; gives the map its orbits, belts and names |
| Interface | `src/ui/engine.ts`, `digicam.ts` | Go to, follow, orbits on the map, a page for every number of every body |

**Light.** Colours are not stored: reflectance by wavelength (round shapes, PRIOR), a temperature for every place, black-body suns. A star picked in the galaxy shares its red light among the suns of its system, so arriving adds none. The field draws a star with the colour of a population and one weight for all; where its suns take over they begin with exactly that light and come to their own by a tenth of the distance (`body/arrive.ts`). Measured in the picture at 72 and 70 pc: an invented star steps by 0.3 % in each channel; a catalogue star by about 2 %.

**The road.** *Places, Views, Star ahead*, or a double click on a star that stands apart while flying. The seed comes from the galaxy's seed, the star's number and place. The system is made at once; the star field's point leads the way until the field's near limit passes it, and there the system's suns take over, in the same picture. Never both, never neither (tested).

**Edits.** Each changed value is one entry, `{"B1.orbit.e": 0.2}`, in the link beside the seed; the record is made again from both. `-id` takes a body away. Values out of bounds, or not numbers, are passed over. What would not last is drawn all the same, with a line that says so.

## The switch

There is none to turn: with no system in the scene nothing of this runs, and the ring shader is not even made. A system with no rings uses the body trace as it was, word for word. Checked: the shader's text, and the linear light of the built-in two suns before and after this work, equal bit for bit (software, 320 x 200).

**The setting that bounds the cost** is *Bodies of a star system* (`systemBodies`, 4 to 32, first 16): the most spheres in one picture. The suns, the ball one is at, then those that send most light.

## Hooks in shared files

| File | Hook |
|---|---|
| `body/scene.ts` | `Sphere.reflects`, `.ring`, `spin.axes`, `spin.way`; `BodyScene.calm`, `.arrival`; `sentAt` |
| `body/frame.ts`, `body/warm.ts` | read `reflects`; heat of far bodies by `brisk.ts` when `calm` is set |
| `body/trace.wgsl`, `body/light.wgsl` | four marked places, `// #ring`; they go when there are no rings |
| `body/pass.ts` | second pipeline and two bindings (17, 18) when a scene has rings; `compile` asks once |
| `renderer.ts`, `renderer-owner.ts` | `prepareBodies`, `heldStars`, one line before `body.write` for an arrival. The error road wrote the scene as JSON and could not write its time (a whole number of 96 bits): mended in two places |
| `subsystems/camera-starfield.ts` | `held()`: the stars now in memory, to pick one |
| `scene/stellar-partition.ts` | keeps the weight it worked out (`scale`) |
| `session/renderer-session.ts` | `starSystem`, `showSystem`, one line in `frame` |
| `ui/engine.ts`, `ui/digicam.ts`, `ui/schema.ts` | names, flights and time for any system; pages `bodies` and `body`; `systemBodies` |
| `headless.ts` | `starSystem` for tools |

## Counts, 3024 x 1890

No frame rates: this was made on machines without a graphics card.

| | |
|---|---|
| Passes | none new: `body trace` in 8 strips, as before |
| For each pixel and sphere | one test of about 40 operations; at most 32 spheres, 16 by default (the built-in system: 4) |
| For each pixel and ringed planet (at most 3) | the crossing of a plane, about 60 operations. On the ring: 4 texel reads, and for each sun one single-scattering law of about 90 operations |
| Ground or cloud of a ringed planet | 4 texel reads for each sun, for the ring's shadow |
| Loops | all bounded: 3 rings, 2 levels, the suns (at most 6) |
| Memory for rings | 442 kB: 1024 x 27 texels of 16 bytes, and 256 bytes of numbers. Made with the first ring |
| Shaders | one more variant of the trace, made in the background when the first ringed planet comes; until then planets are drawn without rings |
| Page, a frame while something moves | about 2 ms on one busy cloud core for 16 to 32 bodies: places, frames, the shader's rows |
| Page, once a system | 0.5 ms to make it. Heat of a far body: a closed form in place of 77 ms of sums |

## Faults still seen

- **Giants are plain balls.** One colour, no bands, storms or haze. Thick air (over two bars) and seas are a colour too. Only dry rocky ground has a land pass, and only the two nearest such worlds get it; icy moons are plain.
- **Belts are on the map and in the record, not in the picture.** So are comets' tails and comas: a comet is a dark ball of a few kilometres.
- **Rings vanish when they are under a pixel wide**, and with them their share of the planet's light. The light passed between grains is an estimate. Moons do not throw their shadows on rings, and rings do not light the night side.
- **A catalogue star that stands before the one flown to vanishes at the hand-over**: the star field then begins at its usual limit for all stars, and catalogue stars were drawn nearer until then. Only near the Sun.
- **The spectra are typed from memory** (PRIOR), and so are a star's radius and warmth from its mass (some 10 %).
- **Real stars of the catalogue near the Sun get invented systems too.**
- Orbits are fixed: planets do not pull on each other or on their star. No slow turning of orbits.
- An ellipse of a moon counts from its planet's equator, also for far moons that keep to the orbit's plane in nature.

## What comes next

1. Bands and weather for giants, from `cloud/planet-giants`, as a pass of the same trace.
2. Belts and comet tails through the march, as thin fields of the system's frame.
3. Ice ground for moons in the land pass.
4. The date of the next eclipse here.
5. The tables of reflected light move to the shared material rows of `src/engine/matter` (note of the join).

## Checks

`tests/unit/systems/`: same seed same system; 300 seeds pass the rules for lasting; energy and pole of every orbit, today and a billion years either way; a locked moon's face; a transit; the picture's choice of bodies; no ring code without rings; the star's hand-over; link, undo, bad links; the map. `tools/systems/capture.mjs` draws any system in the software browser. `npm run compile:wgsl` reads the trace with rings.

State on 24 December 2026, merged with foundation-next at c498408d: typecheck and shader validation pass; 2,423 unit tests pass and three fail, the same three as on foundation-next alone (`splat.test.ts` merger flux, `ism-continuity.test.ts` barred association median, `soft-browser.test.ts` where a cloud machine has its own browser). `compile:wgsl` as a whole ends with faults: 22 long passes of the galaxy that its views did not draw on this machine, none of a star system; the part with rings was run by itself, drawn, with none. The linear light of the built-in system was compared again after the merge: equal bit for bit in both poses.
