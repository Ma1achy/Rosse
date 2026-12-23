# galaxy-census: a realistic population of galaxies for every age

Read `COMMON.md` and `LOOK.md`. Owner's order: make sure the distribution of galaxies, star formation, gas and so on is realistic, and based on how old each one is supposed to be. Branch from `origin/cloud/octree-base`.

**What the code does today (first reading, check it).**
- `photoreal/src/photometric/deep-field.ts`: the far background follows measured counts, with an evolving luminosity function and types. A fair start.
- `surprise.ts`: a new galaxy starts from a preset picked with equal chance. Mass comes from a simple curve, gas from mass, and a "lookback" of at most 1.4 billion years nudges gas and bars. Companions 18 % and mergers 18 % are chosen for show.
- `physics/galaxy-model.ts`, `physics/gas/*`: masses, gas, depletion time and one mean disc age. No galaxy has a star formation history, so its colour, gas, dust, metals, clusters and nebulae do not all follow from one past.
- Near, middle and far galaxies come from different rules. In the end there is one seeded universe to fly through, so a far smudge must be the same galaxy on arrival.

**1. Review the measurements** with sources and errors, from today back to the first galaxies: mass function by type; star formation against mass (main sequence, its spread, quiet and starburst galaxies); share of quiet galaxies by mass and surroundings; atomic and molecular gas against mass and star formation; metals against mass and star formation; size against mass by type; bulge share, bar, ring and arm-type shares; merger rate and visible time; spin and flattening; dust against mass; black hole mass and share active; satellites, groups and clusters, clustering and type against crowding; cosmic star formation history. Correct for what surveys miss. Respect the held-out list in `COMMON.md`: never fit to a held-out galaxy or a sample containing one.

**2. One galaxy record.** Place and time in the seeded universe, halo mass and surroundings -> growth history and star formation history -> stars by age and metals, gas, dust, black hole -> size, spin, bulge, disc, bar, arms and mergers -> all drawn parameters, by one function. Age matters: early galaxies are smaller, clumpy, gas-rich, thick and rarely barred; quiet ones are red, gas-poor and smooth. Published fits and halo-to-galaxy links are fine: no big simulation at run time. Same seed, same galaxy, whatever the distance or the order of asking. Cost: microseconds for a far one, milliseconds for a near one, with bytes stated.
The history feeds everything inside the galaxy: star colours by place, cluster ages, star-forming regions, remnants, planetary nebulae, gas and dust. `cloud/nebula-census` takes over from there; agree on the hand-over (star formation history, gas, metals, by radius) and read its branch as it grows.

**3. Two ways to ask.** *True universe*: draw in proportion to nature. *Showcase* (the Surprise button): choose more interesting ones on purpose, with a stated weight, but each one must still be a galaxy that exists, with every property agreeing. A user may set age, mass, type or surroundings, and the rest follows with its real spread.

**4. Prove it.** Draw at least 100,000 at each of six ages. Put our curves on the measurements for every relation in part 1, before and after, and also for pairs of properties together: colour with mass, gas with star formation, size with type. Check that a fly-in keeps identity, light and colour from dot to disc. Rosse's own real galaxies and presets must keep their measured values.

**5. Show it** on `cloud/galaxy-census-images`: a page of curves; a sheet of 48 galaxies drawn at random from today's universe at one scale, and the same at 3, 7 and 10 billion years back; one galaxy followed through its life; a cluster beside an empty region. If the renderer cannot draw a kind yet (clumpy early discs, thick discs), say what must be built.

**Pass** when each relation lies inside the measured spread or the gap is stated with its cause. Write `photoreal/docs/galaxy-census.md`: a one-page plain answer to the owner first, then law, source, before, after, and what must be built. Put the new code behind a parameter with tests; do not change the default until the owner has seen it. Follow the pass rules in `LOOK.md`.
