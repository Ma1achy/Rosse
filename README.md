# Pictures: early universe

Made by `photoreal/tools/objects/early-universe/` on `cloud/early-universe`. All from one seeded universe (seed 1), except that close-up galaxies are picked by kind from the same record function. Design and checks: `photoreal/docs/objects/early-universe.md` on that branch. All in `early-universe/`, 1600 px or more, full colour. `*_linear.npz` holds the linear light at half size (`rgb` × `scale`).

"Labelled view" means that something is drawn that an eye would not see.

| File | Shows |
|---|---|
| `web_z0.png`, `web_z1`, `web_z3`, `web_z6`, `web_z12` | Far view. One place, one camera, at five ages. Gas is a labelled view (violet cool, amber hot); galaxies shine in their own light but are drawn 6 times too large. Gas contrast is raised 2 and 3 times in the last two |
| `deep_field.png` | The same universe as an infrared deep field, 130 x 73 arcsec, to z = 14 |
| `one_galaxy_ten_ages.png` | One galaxy of the Milky Way's mass, from 450 million years to today, one scale |
| `eye_and_camera.png` | Six ages seen from here: by eye (top) and by a camera whose bands follow the redshift (bottom). Dimming with distance taken out |
| `clumpy_disc.png`, `thick_disc.png` | Near view. Gas-rich discs from above and from the side |
| `dusty_giant.png` | 650 Msun a year, almost all of it hidden by dust |
| `compact_starburst.png`, `blue_dwarf.png` | A dense early burst; a faint, ragged dwarf |
| `quasar_halo.png` | A quasar at z = 3.1 lighting its halo in Lyman-alpha, in the colours that reach us |
| `first_galaxy_bubble.png` | Middle view. Labelled: neutral hydrogen (blue), gas being ionised (pink), and the galaxies that did it |
| `first_star_wide.png`, `first_stars_near.png`, `first_explosion.png` | The first stars from 10 kpc away and from 200 pc; the first supernova |
| `flight.mp4` | The outward flight with the clock stopped: from a spiral like ours to the last scattering layer |
| `rounds/` | Small pictures from every round, faults included |

## The rounds, and what was wrong
1. Galaxies: clumps like rocks, grey veil. Web: clusters as white balls, stripes.
2. Softer clumps. Clusters still balls: matter now falls in along its threads.
3. Dusty giant was not dusty. First nebula had no edge.
4. Bubble seen from outside; camera moved in.
5. A real transport error (thick steps too bright) and a stale value (clumps glowing in clear air) found and fixed. A unit test now guards the total light.
6. Very gassy early galaxies looked like furry cakes: gas of unsettled galaxies is now torn open.
7. Explosion: oxygen and hydrogen shells separated.
8. Flight: beads turned into streaks, view blocks widened.
9. Flight opens on a galaxy like ours; more galaxies near home. Gas flashed by up to 20 % of full brightness a frame at speed: it now melts into its mean before each fast stretch, 5 % at most.

## What still gives it away
- Disc texture is noise, not flow; thick discs still look a little combed.
- Star clusters are equal round dots; they need more spread in brightness.
- Colours are pale. True for young stars, but nebulae in the discs should stand out more in red and green.
- The flight's end is a plain glow at the right temperature, waiting for `cloud/cmb`.
- No close view of a compact red source. No radio, X-ray or dust-glow pictures.
