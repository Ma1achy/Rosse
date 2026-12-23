# Pictures of the nebula census, second pass

Text: `photoreal/docs/objects/nebula-census.md` on `cloud/nebula-census-2`. Made by `photoreal/tools/objects/nebula-census/`, a CPU marcher, **not the renderer itself**. Linear light, glare, film curve; no survey stretch. Lines: H-alpha rose, [O III] teal, [S II] gold.

**Look at these first**
- `arm-visible.png`, `arm-lines.png`: 2 kpc of an arm. Regions gather into complexes along dust lanes, older groups lie scattered round them.
- `galaxy-<name>.png`: top face-on, bottom 45 degrees; left lines, right visible; one exposure for both tilts.
- `ages.png`: one spiral at 4, 7 and 13 Gyr, one exposure.
- `lineup.png`: one true scale, from a 3 pc region to a giant, a remnant, planetary nebulae. Each panel has its own exposure.

**Curves** (orange first pass, blue now, black measured)
- `curves-place.png`: clustering against M33, M31, LMC and SMC measurements; age, size and density across an arm.
- `curves-evolution.png`: the census against age, gas share, size and mass.
- `curves-all.png`, `curves-<galaxy>.png`: counts, brightness, sizes, remnants. Measured slopes are lines set to our height: the catalogues could not be opened here.

`rounds/`: `round-*` first pass, `2-round-*` this one.

**What is still wrong**
1. The LMC's brightest region is usually 3-4 times too faint (2 seeds of 12 come close), and its Wolf-Rayet stars about half the count. Its input holds a long-term mean of star formation; today's is higher.
2. M31's brightest region is now some 4 times too bright, worse than before, and its regions fill the middle: its gas map has no ring at 10 kpc.
3. Too few regions wider than 50 pc; bright ends of M31 and M33 too flat.
4. Clumping is too strong below 100 pc in the dwarfs, and neighbours in space are not close enough in age.
5. Giants look like groups of blobs, not webs of loops; fronts are all drawn out along the same shear; dust lanes along arms are weak.
6. In whole-galaxy views regions are white dots, and too many show [O III] cores. Galaxies of one seed share their gas pattern, so M33 and the LMC look like sisters.
7. In `ages.png` the faint outer arm is a string of smooth lumps.
8. Drawing a galaxy's census takes about 2.5 times longer than in the first pass.
