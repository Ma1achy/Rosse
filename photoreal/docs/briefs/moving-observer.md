# moving-observer: everything a moving or deep-set camera sees

Read `COMMON.md`, then sections 3.2 and 3.3 of `../objects/black-holes.md`, `../objects/lensing.md`, `photoreal/src/photometric/physics/lensing/`, and `rays.py` on `cloud/compact-objects` (`camera_local` already gives the local photon energy for a hovering or orbiting camera). Metrics belong to `cloud/metrics`, the lens system to `cloud/lensing-system`; you own the observer and what frequency shift does to all light in the engine.

- **One rule for all light:** ratio g = (k.u at the camera)/(k.u at the source), covering gravity, dragging of space, source motion, camera motion and cosmic expansion together. Surface brightness goes as I_nu/nu^3; points gain by their own rule. Never RGB times a power of g.
- **Work out and test:** hovering camera sees the whole sky blueshifted; free fall; circular orbits with aberration and beaming; near a spinning hole, a camera carried round with space sees the two sides of the sky shifted differently, while light merely passing the hole and reaching a distant static camera keeps its frequency. State each case plainly, with exact checks.
- **Fast flight in empty space:** aberration, Doppler, searchlight effect, apparent rotation of nearby objects and light-travel delay, at 0.1, 0.5, 0.9, 0.99 and 0.9999 c, through a star field, past a galaxy, past a planet. The microwave background becoming visible ahead.
- **Faster than light** is not physical for a camera in flat space. Offer two honest options: a warp-bubble metric (hypothetical, traced properly, with what is known of its view and its horizons) and a plain "ignore relativity" travel mode. Say how to pass between modes without a jump.
- **Options:** aberration, Doppler colour, beaming and delay can each be turned off, all parameters of the one pipeline; default is all on.
- **Engine cost:** which spectral bands must be kept so any shift can be applied after the march, how lines move, how the stored distant sky is resampled, how stars out of view ahead come into view, precision, and operations per pixel. Say what in our code uses fixed observed bands today (`file:line`) and what must change.

Deliver the design, the build table, a tested reference implementation and pictures plus clips on `cloud/moving-observer-images`, with `LOOK.md` applied to them.
