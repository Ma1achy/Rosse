# UNIFY: one engine that works, first

The owner, 24 December 2026: 'I think at this point we should just unify everything and make it all work as pre alpha POC and have a sane architecture that can be built upon. Take everything in flight, pause its state, write a list so you don't forget. And then just do the actual make the engine work, unify everything in and then resume the expansions after. If anything in flight isn't helping us build a single engine and system it should be paused.' And: 'the code base reorganisation and the architecture and engine work now', 'just get everything we have already designed in', 'and using the planned systems / content unify them in also'.

## The proof of concept, in one flight, live in the browser, without a cut
Many galaxies at real distances -> into one galaxy -> to any star, whose system builds on rails -> a black hole with its disc on the way -> a world from orbit, with air, clouds, weather and sea -> down to a shore with ground, plants, animals -> a town with people or others -> up past a station and a ship -> back out. The clock runs and jumps. A photograph keeps the place and opens it again. Everything found goes into the field guide. Every band works or says what is missing.
First form of each is enough. It must not crash, must never show black, and must be one system.

## The order
**0. Publish** the present candidate, so that the page stands on the new engine.
**1. The spine** (one builder, local): `src/engine/` as docs/modules.md describes it: the kind and its record, generated rows and readers, one queue for jobs and builds with one budget, one light list and shadow rule, the shared fields with their owners, one `Matter` with the shared material rows, a host for meshes and instances that joins the picture by distance, the template kind and its free tests. New files; it stays out of the galaxy march and of the body pass while the ports work there. First kinds: a grey ball at three levels, loose stones, one laid building.
**2. The seven ports** now running (universe, far sky, systems, living planet, galaxies, stars and holes, mends) are read and joined one at a time by the integrator.
**3. The split** of the hot files, H1 to H8 of docs/modules.md, once the ports are in: no file of thousands of lines, no hand-numbered rows, nothing in the engine that names a kind.
**4. Content comes in as kinds**, many at once, one job a kind, by 2.6 of docs/modules.md, from the makers that already exist. No new design, no second light, sky, film, material or tracer. In this order:
   1. land's writers: ground from history, rock bodies, rivers and lakes, climate and the map of winds and currents, weather, shore
   2. materials: the shared maker's best families, by the catalogue MATERIALS.md
   3. plants and moss, trees and forests; fungi
   4. bodies: the shared builder, with animals, birds, reptiles, fish, generated creatures, their motion and niches
   5. buildings, architecture, settlements; other peoples and their things
   6. spacecraft, stations, instruments, space builders
   7. seas with life, reefs, floating islands, ocean world; cloud life; star life; rock world; dinosaurs
   8. worlds: the 256 of the atlas, the little system, studio worlds, nods with true addresses
   9. around it: names and search, field guide, picture codes and links, controls, sound view, observing and planner, inner zoom, causal chain ('Why?')
**5. Then the expansions again**, from PAUSED.md, each as better records and kinds in the engine.
Speed runs beside all of it: 60 pictures a second at 3024 x 1890 stays the aim, measured on the real chip.

## What a content kind must hand over
A folder `src/kinds/<id>/` that draws at level 0 with nothing ready, its records from seed and place, its shapes made in a worker, its surfaces as material rows, its tests, three scenes, one picture OLD (offline) left and NEW (engine) right. Light, sky, air, film, weather and time come from the engine.
