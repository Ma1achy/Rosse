# Rock world

Part 1 is the owner's brief, unchanged. Part 2 checks its numbers and fills gaps; where they disagree on what it IS, part 1 wins. The starting inspiration is Erid in Andy Weir's novel *Project Hail Mary*; the world and its people here are to be our own.

## 1. The owner's brief

**Planet**
- Super-Earth, ~2 g, fast spin (~6 h day), strong magnetic field.
- Dry CO2 air, ~210 °C, 100+ atm: a supercritical fluid, both
  gas-like and liquid-like.
- Pitch black at the surface. No water, no ammonia.

**Biochemistry**
- Silicones (silicon-oxygen chains), which dissolve unusually well
  in supercritical CO2. The air itself is the solvent.
- Life is densest in deep basins, where the pressure is highest.
- Energy: heat and minerals from volcanic vents.

**The rock guy**
- Actual rock: interlocking silicate plates, grown not worn.
- Silicone muscle in the joints; CO2 pumped through stone veins.
- Squat, boulder-like, radial, many-limbed. Still = looks like scenery.
- Eats minerals, grows in layers, heals by re-cementing cracks.
- No eyes. Hears through his whole body; speaks in chords and knocks.
- Very strong, very long-lived, literal-minded, loves building.

**Biosphere**
- Pebble grazers, crystal "forests" on vents, reef-like living cliffs.
- The dead become terrain: hills are ancestors.

**Look and sound**
- Basalt, glass, mineral veins; faint glow only near lava.
- Render by sonar: sound pulses reveal the landscape.
- Heavy, slow, shimmering air; sound carries for miles.

**Worldgen rules**
- Spawn if: high gravity + dry + CO2 > 100 atm + 150-300 °C + volcanic.
- Some boulders are alive. Never mark which.
- Lineage: `independent`. Attracts Astrophage (CO2 to quarry).

## 2. Checked numbers and open points

Air density is from the Peng-Robinson law at 210 °C and 2 g, taking the air as equally warm at all depths.

**The basins idea is right, and strong.** At 100 atm the air is 120 kg/m³, a dense gas: a poor solvent. It thickens fast with depth, and dissolving power goes with density:

| Depth below the plain | Pressure | Density |
|---|---|---|
| 0 | 100 atm | 120 kg/m³ |
| 2 km | 160 atm | 200 kg/m³ |
| 5 km | 330 atm | 410 kg/m³ |
| 10 km | about 900 atm | about 800 kg/m³ |

So the plains are near desert, life thickens downhill, and the floors are a sea without a surface. That gives the world its regions. Life's limit is a density, not a height drawn on a map.

**Darkness needs a cause.** Clear CO2 of this depth would let about a tenth of the daylight through: a dim, red, shadowless day. Pitch black needs a thick high cloud or dark dust, or a world far from its star. This agrees with the heat: 210 °C is cool for so much CO2, so little sunlight can be reaching it. Choose the cause, store it, and let the air model give the dark.

**Lamps.** Light goes about 1 km in red, 500 m in green and 200 m in blue before it scatters, on the plain, and about a third of that at 5 km depth. Lava is a black body at its own temperature, seen inside a soft red-weighted halo. Rock cooler than about 500 °C shows no glow to the eye.

**A heat camera sees little.** Everything is near 210 °C, peaking near 6 µm, through air that is itself opaque and glowing in much of the infrared. Only vents, lava and warm bodies near by stand out. That makes sonar the honest main view.

**Shimmer.** The air bends light 60 times as strongly as sea-level air on Earth on the plain, and near 200 times at 5 km. Over warm ground, edges swim within metres. Air this dense also bears weight: it carries 4 % of a rock's weight on the plain and 15 % at 5 km, so dust hangs and things drift.

**Sound.** About 330 m/s here (ideal gas; correct it for density). An echo from 100 m takes .6 s, and from 1 km 6 s, so the picture truly arrives late. The dense air grips rock nearly 100 times as firmly as ours, so bodies hear and speak well through it; rock still throws back over 98 % of a sound. Carrying for miles holds for low notes, and best where layers of air bend sound back down; CO2 swallows high ones. Take the loss by pitch from published data.

**Spin and shape.** 2 g with an Earth-like make-up means about 1.7 Earth radii and 6 masses. A 6-hour day makes it a few percent wider at the equator than pole to pole.

**The sound view.** One view mode of the one renderer, for any world with air, water or solid ground, not a filter over the picture:
- Pulses from a source spread at the speed of sound; surfaces answer by hardness, roughness and angle; the answer returns late, and fades by distance and pitch.
- Low notes give far, coarse shape; high notes give near, fine shape. That is the sharpness limit, like a telescope's.
- What sound gives is distance, hardness, roughness and motion (pitch shift). Show those and say on the picture that its colours are a key, not light.
- Between pulses, a memory of the last answer fades. Creatures, falls, vents and footsteps are sources too, so the world lights itself by its noises.

**Gaps to settle, with a reason for each:**
- Silicones start to come apart not far above 210 °C, sooner with water, acid or alkali. That fits a dry world and could set its upper limit; say how life mends them.
- What moves energy: which minerals react with which gases at the vents.
- How a mind and speech live in stone: nerve paths, time scale, one thought in how long.
- Ancestors as hills: rate of growth, death and burial, so the number of hills follows from the number of lives.
- "Never mark which": no label, outline, hover text or tell in any view, the inspector included. Heat, sound and patience are fair ways to find out.
- The predator of Astrophage dies by nitrogen; this air has none unless you add it, so it could live here.

**Where it lives.** `imaginedLife`, off by default. Bodies grow in `life-core`; the chemistry is a row in the table of `other-life`. The spawn rule asks only the planet record.

**If your job is rock-world:** this file is your job.
