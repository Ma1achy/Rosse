# LOOK: extra rules for jobs judged by their pictures

The first compact-object pictures had tested physics and looked poor: plastic balls, a solid drum for a disc, smooth blobs for lobes, plain cones for jets. The owner rejected them. In these jobs the picture is the deliverable and correct physics is the floor under it. These rules come on top of `COMMON.md`.

**1. Rendering research first, before any code.** At least 15 sources on how the thing is *drawn*, read in full where they are open: film and visualisation papers and production talks (black hole films, volume rendering of simulations, planetarium and agency visualisations), GPU ray-tracing papers, real-time volumetric work (clouds, fire, plasma, dust, noise with flow), demo-scene and engine write-ups, and simulation papers whose figures show the true structure. For each: what makes it look good, the method, its cost, what is physically wrong, and what we take. Read text for method and maths only; copy or run nobody's code. Put this in the document as its own section.
**2. A target list.** From real images and published simulation renders, write down 10 or more visible features the object must show (edge softness, filament widths, contrast range, colour change, knots, asymmetry, motion). Study pictures as references; never paste or trace them. Then mark each feature as shown or not in your own final views.
**3. Volumes are marched**, with emission, absorption and scattering, structure over at least three decades of scale, and soft boundaries where nature has them. A smooth analytic shape with noise painted on is not enough.
**4. Honest light.** Linear light saved; exposure, film curve and telescope glare applied after, and shown apart. Glow is scattered light, surrounding hot gas or glare from a true brightness, each named.
**5. At least five rounds.** Render, look at full size, write the three worst faults, fix, repeat. Keep a small picture from each round in the images branch, so progress can be seen. Compare beside your references each round. Do not stop at the first correct picture.
**6. Fewer things, finished.** If time runs short, finish one object well and say what is left.
**7.** Views at least 1600 px wide, supersampled so edges are smooth; no blank black backgrounds: put a real star field or the parent galaxy behind.
**8. It must glow.** Do not use an asinh or other survey stretch for the main picture: it lifts faint light, flattens bright light and makes everything look painted. Expose like a camera: linear light, wide-winged telescope or eye glare from the true brightness applied to everything (gas and surfaces, not only point stars), then a film-like curve whose highlights roll off towards white while the colour stays in the fall-off. Keep a survey-style version only as a second picture. The job `cloud/glow` is making a shared tool for this (`photoreal/tools/develop/`); use it once it is pushed.
**9.** Save PNG files in full colour, never with a reduced palette. Keep the linear float image too, so it can be developed again.

## Keep passing until it is really impressive

Owner's standing order: keep doing passes, and keep researching online, until it looks really good. The number of rounds in a brief is the least, not the goal.

Each pass: (1) put the newest picture beside real photographs and the best renders you have studied, at the same size and blur; (2) name the three things that give ours away; (3) search again for how others solved exactly those, papers and working renderers, and note the sources; (4) fix the cause, not the picture; (5) render the same views again, keep the old ones, and say plainly if it got worse. Go back if it did.

Stop only when a careful person would not pick ours as the fake at first look, in every view, still and moving, or when two passes in a row bring nothing. Then write what still gives it away and what the next pass should try, so another job can carry on. Good looks never excuse wrong physics, and running cost is reported with every pass.

## Every pass also makes it cheaper

Owner's order: optimise all of the planet, compact object and other object work, as well as improving how it looks. The target for the whole frame is 60 fps at 3024x1890 on a laptop GPU, with other things on screen, so an object that fills the view has about 8 ms, and one that covers a few hundred pixels well under 1 ms.

Each pass, after the look: (1) count what one covered pixel costs (steps, noise octaves, map reads, light steps) and what the maps cost to make and hold; (2) name the biggest item; (3) cut it without a visible change: move what does not change with the view into a map, skip empty space, take steps matched to pixel size, drop octaves finer than a pixel, share light between neighbouring samples, reuse the last frame; (4) show the full and the cheap version beside each other at full size and with contrast raised 30 times, still and in motion. No plain drop in resolution, no shimmer, no visible settling. Give three settings: reference, default, cheap. Write portable WGSL within WebGPU's default limits.
