# stars-close: stars you can fly up to

Read `COMMON.md`. The renderer draws stars only as points today. Find how their spectra are made (`photoreal/src/photometric/`) and join onto that light exactly.

Cover:
- **Surface:** limb darkening by band, granulation and supergranulation scaling with gravity and temperature, spots, faculae, activity cycles, differential rotation, gravity darkening and oblateness of fast rotators.
- **Above the surface:** chromosphere, spicules, prominences, loops, corona, flares, mass ejections, winds, by band.
- **Kinds:** M dwarfs, Sun-like, A to O, Wolf-Rayet, red giants with huge convection cells, supergiants, AGB stars with dust shells, luminous blue variables, white dwarfs, brown dwarfs with clouds, protostars, metal-poor stars.
- **Changing stars:** Cepheids, RR Lyrae, Miras, eclipsing and contact binaries, tidal shape, mass transfer.
- **Systems:** multiplicity, orbits, clusters seen from inside.
- **Exposure:** how a star surface, its corona and the sky behind sit in one physical camera; glare from the existing telescope model.
- **Size change on approach:** point to disc to surface, conserving light at each step, with no pop.
- **Magnetic field:** a cheap procedural field that shapes spots, loops, prominences and the wind together, with zero divergence, evaluated at any time from the seed.

Reference implementation: one star generator taking mass, age, metallicity, rotation and seed, giving surface and corona in several bands, for at least seven kinds of star. Test the integrated light against the point star's spectrum.

## Owner's notes for the second round (stars-look)

"A lot more volumetric, glowy, turbulent, filamentary. The surface of the Sun is almost hairy, as well as having these cells."

- **Two layers seen together.** Below: convection cells. Above: a hairy canopy of fibrils, mottles, spicules and dark filaments combed along the magnetic field, swirling round spots like iron filings, standing up at the limb like grass, and lying flat over the quiet network. In the hydrogen-alpha line the hair dominates; in ordinary light the cells do; line wings show both. Draw the canopy as a marched volume of fine threads guided by the field, not as a texture on the ball.
- **Plain Voronoi cells are not enough.** Real cells have uneven brightness, no drawn outlines, dark lanes that open and close, tiny bright points and threads in the lanes, splitting cells, turbulence down to the smallest visible scale, and larger flows sweeping them into a network.
- **Study real high-resolution pictures first**, as references for look and statistics only, never traced or pasted: the Inouye solar telescope (granules, spots, hydrogen-beta fibrils), the Swedish 1-m and Goode telescopes, Hinode, IRIS, Solar Dynamics Observatory, Hi-C, Solar Orbiter's extreme ultraviolet imager, Parker Solar Probe, eclipse composites of the corona, and amateur hydrogen-alpha and calcium pictures (whole discs, prominences, close-ups). Note for each its band, true scale, processing and whether contrast was inverted or sharpened, since many amateur pictures are inverted so the disc looks more three-dimensional. Say which look each of our pictures aims for. View them on the web; keep no copies in the repository.
- **Measure from them:** thread width, length and spacing; spectrum of brightness; cell size and contrast; how fibril direction follows spots; how the limb thins out. Compare ours in the same units.
- Then apply the same physics to other stars, scaled by gravity, temperature and field.
