# Star life: Astrophage, plasma-origin variant

Astrophage, Taumoeba and the Petrova line come from Andy Weir's novel *Project Hail Mary*. The variant below, a plasma being that gained a shell, is the owner's. Part 1 is the owner's brief, unchanged. Part 2 checks its numbers and fills gaps; where they disagree on what it IS, part 1 wins.

## 1. The owner's brief

**Premise:** Plasma life native to stars that acquired a material shell.
Not biology that evolved exotic physics.

**Organism**
- Core: self-organised plasma. Its configuration is the "genome"; no DNA needed.
- Shell: carbon-onion, always a broadband absorber (black), ~370 K.
  No reflective mode.
- Energy: stored as neutrino mass. Excess heat goes inward to storage, so
  the shell self-regulates its temperature.
- Propulsion: plasma shifts heat to one face, which emits IR at the
  Petrova wavelength (~26 µm).
- Death: plasma configuration collapses and releases the stored neutrinos.

**Life cycle**
1. Lives and feeds on the star (its habitat).
2. Plasma core divides there by physical bifurcation.
3. Migrates to a planet with atmospheric carbon.
4. Quarries carbon to complete the new shells.
5. Returns to the star, or spreads to another.

**Ecology**
- Star = ocean; planet = rocky island visited for materials.
- Growing populations dim the star, like an algal bloom.
- Predator: Taumoeba. Killed by nitrogen.
- Panspermia: Taumoeba reaching nitrogen-bearing worlds die there, and
  their remains seed the biosphere. They never colonise these worlds.

**Worldgen rules (suggested)**
- Infected star: reduced luminosity, cooler planets, and an IR migration
  arc (Petrova line) from star to carbon source.
- Carbon-bearing atmosphere: candidate quarry world.
- Taumoeba present + little or no nitrogen: predator population survives,
  Astrophage kept in check.
- Taumoeba arrival + nitrogen: predator dies, chance of a seeded biosphere.
- Seeded worlds share related biochemistry; unseeded worlds needn't.
- Scale effects by infection stage: none, early, bloom, collapse.

## 2. Checked numbers and open points

**What is invented:** storing energy as neutrino mass, the plasma that holds itself together inside a cool shell, and the narrow drive line. State it once. Everything after that is ordinary physics.

**Two kinds of light, never mixed.**
- The shell is a black body at 370 K: its spectrum peaks near 7.8 µm, not 26. It emits about 1 060 W/m².
- The drive is a narrow line near 26 µm from one face. It is not heat: a black body peaking there would be at about 112 K. Store it as a line with a direction, beside the Planck spectrum. Thrust is power / c.

**On the star.** The photosphere shines 6.3e7 W/m² at 5 772 K; a shell gives back about 1/60 000 of that as heat. So a swarm is a true dark patch at every wavelength: at 26 µm its heat is still only 3 % as bright as the star's surface. It dims all colours alike, so the star does not turn redder. It shows as grey-black mottling and streams, not flames.

**Dimming, for a Sun, by share of the surface covered** (10 µm cells):

| Cover | Cells | Power stored | Mass gained | Earth-like planet cools (no feedback) |
|---|---|---|---|---|
| .1 % | 8e25 | 4e23 W | 4e6 kg/s | .06 K |
| 1 % | 8e26 | 4e24 W | 4e7 kg/s | .6 K |
| 10 % | 8e27 | 4e25 W | 4e8 kg/s | 7 K |
| 30 % | 2e28 | 1e26 W | 1e9 kg/s | 22 K |

Ice and cloud feedback may deepen this: pass the dimmed light to the climate map and let it answer. Never set a temperature by hand. Light travels at c: a distant observer sees the infection as it was.

**Carbon is no limit:** a shell .1 µm thick holds about 6e-14 kg, so 10 % cover needs about 5e14 kg; a Venus holds about 1e20 kg.

**The migration arc.** Visible only in a band that holds the line: dark in visible light except as a faint shadow against the star. Its brightness to us depends on which way the driving faces point: outbound cells push light back toward the star, braking cells push it toward the planet, so the arc changes along its length and with the viewer. Its curve must have a cause. Proposed: they leave along the star's field lines, near a pole, then turn for the planet.

**Gaps to settle, with a reason for each:**
- What Taumoeba is. Shared biochemistry on seeded worlds needs it to be carbon-and-solvent life, while its prey is not. Say where it arose and what dose of nitrogen kills it (a pressure, not yes or no).
- How a dead cell seeds a world. Proposed: its chemistry, not its life, carries over: membranes, catalysts and handedness start something new, with a small chance. The relation between seeded worlds is then in those traits.
- Collapse of a bloom: predators, carbon run out, or crowding on the star. What becomes of the neutrinos: they leave unseen, so a mass death makes no flash in light. A neutrino view would show it.
- Nearby stars: spread sets a front across a region of the galaxy, by travel time and seed. Few stars are infected; most of the sky must stay as it was.

**Where it lives in the engine.** Option `imaginedLife`, off by default. One record per star: stage, cover, age, source planet, predator. The star's own light carries the dimming, so planets, climate, nebulae and the light list all follow with no second path. No new renderer: cover is part of the star's surface, the arc is a sparse glowing and absorbing volume, a cell near the camera is an object.

**If your job is star-life:** this file is your job.

## 3. More from the owner's own paper on it (added 24 December 2026)

Same standing as part 1: it decides what the thing IS. Put in our words.

**Where it began.** In the hot thin layer over an old, quiet, magnetic star, charged gas winds itself into helices that hold, split in two and pass on their shape. Those are the ancestors, and they are naked: like a whirlpool, one cannot leave what sustains it. In cooler places (dark spots, the feet of prominences, falling coronal rain) carbon condenses, cages of it close round some helices, and those live through storms that tear the naked ones apart. Steps, each useful by itself: loose plasma; helices; splitting; part shells; full shells; drifting toward carbon; steering by uneven heat; flung to a planet by an eruption; travel on purpose; other stars. One to three thousand million years. So a star is a living place with more than one kind in it, and most old quiet stars may hold the naked kinds even where no shell was ever made.

**One shell, two cores.** Splitting happens at the star, and the daughter has no shell. The parent carries both inside its own to the carbon-rich air, breaks carbon dioxide with stored energy, and grows a new shell around the daughter there. Neither place alone gives a whole daughter.

**Steering without a mind.** The side facing more light warms, the core pushes harder there. It goes to the brightest star, or to the bands of carbon dioxide near a planet. No sense, no plan.

**The hunter.** Ordinary carbon-and-water life with DNA, from the clouds of the home quarry world. It clings to a shell, breaches it and feeds. Riders hide in the shell's cracks and are carried from star to star. What looks like biology on a shell is the hunter's: dead cells, waste, scraps. It arose where there was no nitrogen, so even a little kills it: make the dose a value, low by default. Its dead bodies hand a new world their code, their building blocks and their handedness.

**Balance and invasion.** At home hunter and prey hold each other and the star is hardly dimmed. A newly reached star has no hunter: that is where blooms run away. It is an invading species, not a disease.

**Death.** Shell broken, store empty, or the pattern shaken apart. The core falls back to plain hot gas, the neutrinos leave, an empty black shell remains.

**A machine that uses it living.** A drum, about .4 m wide and .2 m long, turns inside a fixed drum with half a millimetre between. Full cells flow down the gap, turn in over the rear lip by themselves toward a lamp in carbon dioxide's bands behind the front plate, are held to the wall by the spin (about 100 turns a minute, 2 g) and push on the front plate while they shine out of the open rear. Spent ones grow light, let go, drift to the middle and leave. Fuel, bearing and shield are the same living layer.

**Checked, with corrections:**
- Shell .06 ng, a full cell about 17 ng: right. Sunlight at the surface pushes an empty shell with 262 m/s² against 274 of gravity, a full one with 1: hungry cells float, fed ones sink. Use it.
- 1.5 MJ at 86 eV each is 1.1e23 neutrinos, not 1.1e20 (and 2e26, not 2e23, at .048 eV). The gain of about a thousand stands.
- So many cannot lie in 10 µm at 86 eV: packed as tightly as they can be, there are about 5e19 of them at 200 to 270 keV, pressing with 1e21 Pa, some ten thousand million times what diamond bears. That is the size of the one invention. The shell cannot be what holds them.
- One place caps a cell at 1.5 MJ, another gives it 100 to 1 000 times more. Keep 1.5 MJ.
- A skin that takes in all light must also give off all its bands when warm: keep heat and drive line apart, as in part 2. On heat alone the trip of .72 au takes about 5 years and 8 light years about 4 000: a slow kind that needs no strong drive line. A useful second kind.
- Carbon dioxide's strong bands are at 4.26 and 15 µm; the 18.31 µm is the novel's.
