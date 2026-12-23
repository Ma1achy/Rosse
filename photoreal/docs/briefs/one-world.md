# one-world: stand on a planet, see a nebula, fly to it

Read `PLANETS.md`. This is the engine's hardest consistency test: everything seen from the ground is the real thing at its real place, and can be reached.

**State now.** In `cloud/planet-surfaces` the globe and the ground views call one height function (`heightAt`, `height.ts`) with one seed; only the texel size differs. But stars behind planets are plain random filler (`behind()` in `render.ts`), the cloud is one shell at 4.5 km, and no planet has a place in a galaxy.

**Start from** `origin/cloud/nested-frames` (camera = frame + double offset, `rosse-core/frames.ts`). Merge `origin/cloud/planet-surfaces`, then newer planet, star and nebula branches as they become useful. One octree, one march, one camera, no loading screen and no second scene.

**1. Address.** Galaxy, star, planet, place: each from the seed of its parent, so a world is found again from a short address. Choose a star that the galaxy really contains, and a planet made for it.
**2. The night sky is the galaxy.** From the ground: the real stars by position, distance, colour and brightness, the band and its dust from the real march, nebulae and neighbour galaxies where they are, other planets and moons of the system, dimmed and coloured by this planet's air and lost in its daylight. Stars rise and set with its spin. No painted sky as the source; a cached sky is allowed as a level of detail if it is made from the real scene and its error is measured.
**3. The journey.** Ground, air, orbit, system, star field, nebula, inside the nebula, then turn round and find the home star. Every hand-over (page to globe, globe to disc, disc to point, star to raster, far to near nebula) keeps direction, brightness and colour. Constellations change correctly by parallax.
**4. Proof, not only pictures.** Automatic tests: (a) the same ground point from orbit, a plane and standing: height, colour, coast and peak positions agree within the filter size; (b) a nebula's direction and brightness from the ground, through the air, equal those computed from its position in the galaxy; (c) on a long flight nothing jumps in place or brightness between frames beyond a stated limit; (d) out and back returns the same ground to the bit; (e) precision at 1 cm on the ground and 10 kpc away in one frame.
**5. Cost.** Per stage of the journey: passes, samples, memory, streaming, and where the frame would miss 60 fps at 3024x1890 on an M3.

**Pictures and clip:** the same mountain from orbit, 10 km and standing; the night sky from that spot with the target nebula marked and unmarked; the nebula at five distances; the view back; one unbroken clip of the whole journey. Drafts early: a rough complete journey in the first hours is worth more than one finished stage.
