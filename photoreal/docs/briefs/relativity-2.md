# relativity-2: fast flight and the fall into a black hole, second pass

Read `COMMON.md` and `LOOK.md` first. Start from `cloud/moving-observer`; read `objects/moving-observer.md` there and `objects/metrics.md` plus `tools/objects/metrics` on `cloud/metrics`. The rule g = (k.u_camera)/(k.u_source), the bridge metric and the tests exist. This pass makes them something you can fly, and makes it look right. One rule, modes are parameters, no separate renderer.

**1. Apparent turning (Terrell and Penrose), shown properly.**
- Two cases: the camera flies past still things (planet, ringed planet, moon, star, space station with straight edges), and things fly past a still camera (needs light delay; solve the emission time per ray and per surface point).
- Show both agree when they should. 0.5c, 0.9c, 0.99c. A ball keeps a round outline while its markings turn; straight edges far off to the side curve; a passing planet shows its far face; rings bend.
- For each, a strip through the pass and a clip. Shape only, then colour, then beaming, then all together.

**2. The fall into a hole, as one continuous journey.**
- One camera, one carried frame (parallel transported, no jump of the sky between frames), from far away to the end: no-spin hole to the centre, spinning hole to just above the inner horizon.
- Full-sky pictures as well as looking in, sideways and straight out. Cameras: free fall from rest far away, dropped from close, and orbit then plunge. Show how the choice changes what is blue and what is red. Do not claim the view straight out is blue in free fall from far: it reddens. State where the real blue ring is and how bright.
- With and without a feeding disc. Gas inside the innermost orbit plunges and is still visible from inside.
- Interior light far into the ultraviolet and X-ray, and infrared shifted into the visible: use real rest-frame spectra, not a tinted picture. Exposure follows with a lag.
- Star light must be conserved where the sky is squeezed (stars vanished in the first pass).
- Say plainly in the notes where the vacuum answer stops being trustworthy (mass inflation at the inner horizon). Stop there or label it.

**3. Faster than light.** Warp bubble (hypothetical) and plain travel mode. Views ahead, sideways, behind through 0 to 10c in one continuous run, with the black cap opening behind at c. Passing from rocket to bubble to travel mode without a jump.

**4. For the live engine.** Portable WGSL for: the boost and warp ray map, g per pixel, delay for moving objects, and horizon-crossing ray steps with a per-frame table where the metric allows it. Compile it in software WebGPU and compare with the 64-bit truth. Report operations and memory. Aim: flight map under 0.3 ms at 3024x1890, full-screen black hole view under 4 ms; these are estimates until timed on the real machine, say so. Reference, default and cheap settings with error against cost.

**5. Looks.** At least three full passes: draw, judge at full size against real relativity visualisations and LOOK.md, fix, draw again. Sky behind must be a believable galaxy with real star colours, not decoration haze. Views at least 1600 px wide. Push each round as it lands.

**6. Everything here is optional (owner's rule).** The warp bubble is a setting, off unless chosen. Every effect of the camera's motion can be turned off at any time, in flight: one master switch, plus one each for aberration (with apparent turning), colour shift, beaming and light delay. All off is the plain camera: the same picture as a still camera at that place, at no added cost. Switching slides smoothly, with no jump. Test that all-off matches the plain camera exactly. Say what each switch means near and inside a black hole, where the bending of light belongs to the hole and stays on.

**7. Defaults (owner's rule; replaces "Default: all on" in `moving-observer.md`).** Effects of the observer's own motion are off by default and can always be turned off, everywhere, black holes included. Effects that belong to the object always stay: bending of light, the shadow, the disc's own Doppler and gravitational shift as seen from far away, jets, lensing. With the observer's effects off near a hole, the outside sky keeps its true colour and brightness and is only bent. Inside the horizon no camera can stand still, so choose view directions from the falling frame there, blend to it smoothly on the way in, and note it. Show the same fall with the observer's effects on and off, side by side.
