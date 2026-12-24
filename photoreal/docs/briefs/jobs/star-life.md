# Job star-life

If branch cloud/star-life already exists on origin, an earlier run was cut off: read it, keep what is sound and go on from there. Do not begin again and do not force-push. Commit and push every half hour of work, so that a stop loses nothing.

Your job is star-life: the owner's Astrophage variant, life that lives on stars, from a single cell to an infected region of the galaxy.

Run git fetch origin, then read STAR-LIFE.md (your brief: the owner's design word for word, then checked numbers and open points), COMMON.md, LOOK.md and PLANETS.md in photoreal/docs/briefs/ and photoreal/docs/planet-architecture.md and universe-architecture.md on origin/cloud/research-base. Work on branch cloud/star-life, started from origin/cloud/stars-look-3, pictures on cloud/star-life-images. Push early and often, only to your two branches: no main, no force pushes, no pull requests, no comments. Never ask or wait: decide and note it.

Ownership: you own the infection record of a star, its rules, the look of the infected star, the migration arc, the cell, its predator, and how all of this reaches planets. Reuse, do not rewrite: star surfaces from stars-look-3, cloud/planet-climate for what dimmed light does to a planet, cloud/planet-air-2 for a quarry world's air, cloud/universe-catalogue for stars in a region, life-core on cloud/alien-lands for the predator and for the kinship of seeded worlds. cloud/other-life (starting now) owns the table of chemistries: give it one row for this plasma life and read its table rather than write a second. Keep your work in separate modules so it merges easily.

Build:
1. The rules, as plain tested code from a seed: spread from star to star with travel time, growth, stages (none, early, bloom, collapse), quarry worlds by atmospheric carbon, predator and nitrogen dose, seeded worlds and what they share. The owner's rules in part 1 hold; where you must fill a gap, say what you chose and why. Rare by default, all under imaginedLife, off by default.
2. The infected star: cover and pattern that follow the star's own surface, field and flow, neutral dimming at every wavelength, streams leaving along field lines, a bloom like algae seen from orbit, and a collapse. The star's light in the engine must be this dimmed light, so everything it lights follows.
3. The migration arc, in the band that holds the 26 micron line and in others: outbound and inbound streams, direction of the driving faces, its brightness as seen from different places, its shadow against the star in visible light.
4. The quarry world: cells gathering in the upper air of a carbon dioxide planet, seen from orbit and from inside the haze.
5. The cell up close, with a stated scale: a black shell of nested carbon layers whose shape shows only by reflections, edges, neighbours and heat; the drive face in its own band; dividing; an old shell breaking and the core collapsing. A few cells, then thousands. Black must still read as form. Also the predator, feeding, and killed by nitrogen.
6. Planets of an infected star at each stage: the climate map answers to the dimmed light, showing ice and life drawing back.
7. Two seeded worlds whose life shares a chemistry and a handedness, beside an unseeded one.

Keep two kinds of light apart: the shell's heat is a Planck spectrum at 370 K; the drive is a narrow directed line. No tints. Mark plainly what is invented.

Research first, 20 to 25 sources: carbon onions and their optical constants, heat radiation of small particles, self-organised plasma, magnetic field lines and winds of stars, algal bloom patterns and their models, population models of predator and prey, dimming and climate, spread through a galaxy, panspermia, infrared views of dust streams. List them. No imported models, scans or photo textures; photos are only for checking. Read the methods and write our own code; run no downloaded code.

Pictures, 1600 px wide or more: first, early, one sheet with the star at all four stages in visible light and in the 26 micron band; then the bloom close to the surface, the arc from the side and from the planet, the quarry world, the cell portraits, the predator feeding, a planet's surface before and during, a map of a region of stars with the spreading front; full 3024x1890 frames of the best three; one clip of a bloom growing in stretched time and one that flies from the star along the arc to the planet, at 24 frames a second or more. False-colour bands must be labelled on the picture. Judge every picture at full size against LOOK.md and say plainly what is still wrong. Do not present a weak one as good.

Cost: counts at 3024x1890 (triangles, instances, reads and steps per pixel, memory), not frame rates. Target is an ordinary laptop graphics chip with portable WebGPU only. Detail follows size on screen, with no pop.

Do at least five rounds of research, build, picture and judgement. Finish with a document in photoreal/docs/objects/, unit tests, and a plain list of what works, what does not and what the engine must build. No secrets, local paths or personal names of the owner in anything you push.
