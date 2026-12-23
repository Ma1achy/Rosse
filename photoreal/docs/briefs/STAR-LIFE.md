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
