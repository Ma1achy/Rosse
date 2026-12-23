# Alien lands

Imagined land and life for habitable planets. Code: `photoreal/tools/objects/alien-lands/` (places, islands, worlds) and `photoreal/tools/objects/life-core/` (the shared generator of plants and animals). Both extend `living-ground`; the tracer is its `draw/`. Pictures and clips: branch `cloud/alien-lands-images`.

**Labels.** READ: the page or paper text was read. SEARCH: only a search summary was seen. COUNTED: by our own code. DERIVED: arithmetic here. PRIOR: memory. OURS: our choice. INVENTED: no measurement can exist.

## 1. In short

1. **Two numbers of the planet record** switch it on: `imaginedLife` and `imaginedLand`. Both are off by default. One function asks each question: `grows()` and `lifts()` in `world.ts`.
2. **With both off nothing changes.** The scene file is the same byte for byte (test), and the tracer gives the same bytes as the build from before this job on three views (`living-ground/same.ts`).
3. **Floating land has one invented cause**: rock over certain ore belts is pinned to the planet's magnetic field, as a superconductor is. Height, largest size, crowding, tilt and drift all follow from it by ordinary mechanics.
4. **Life is grown from a plan of numbers** (`life-core`). Same seed, same life. A new seed gives a plant or animal nobody here has seen. Animals that fall over, cannot feed or cut through themselves are thrown out by measure, not by taste.
5. **Living light is stored by wavelength in photons** and is dim: 0.005 to 0.045 cd/m2. It lights ground, leaves and fog through real lamps.
6. **Nothing has run on a graphics card.** The pictures come from our path tracer and show what the engine should look like. Section 9 gives counts, not times.

## 2. The two switches

| | `imaginedLife` | `imaginedLand` |
|---|---|---|
| Default | off | off |
| Acts when | on, and `unfit(world)` gives no reason against | on, and the planet has a magnetic field |
| Gives | plants, fungi, animals, living light | floating pieces |
| Seed | the planet's | the planet's |

`unfit()` answers with the reason: no air; the solvent frozen or boiled away at that pressure; hotter than 122 C; no liquid at the ground; under 5 W/m2 of light. Solvents are water, ammonia and methane, with freezing point, boiling point and heat of vaporisation (PRIOR), and the boiling point moves with pressure by the Clausius-Clapeyron law.

The names are those that `cloud/alien-seas` proposed (`imagined_life`, `imagined_land` in its Rust `World`). **To join:** move both switches and the fields `field`, `solvent`, `air` into the one body record of `planet-architecture.md` 2.6.

## 3. Research

The network refused most paper sites, so most entries are search summaries.

| Source | Used for | Label |
|---|---|---|
| [Kiang and others 2007, II](https://arxiv.org/abs/astro-ph/0701391) | photon supply under F, G, K, M stars; dark leaves under red dwarfs | SEARCH |
| [Gale and Wandel 2017](https://arxiv.org/pdf/1510.03484) | steady light on a locked planet lets plants settle where the light suits them | SEARCH |
| [Habitability of planets of M stars](https://arxiv.org/pdf/1610.05765) | how far the red edge might move; that it is uncertain | SEARCH |
| [Koch and others 2004](https://link.springer.com/article/10.1038/nature02417) | 122 to 130 m limit on Earth, from lifting water against gravity | SEARCH |
| [Tree scaling and Euler buckling](https://pmc.ncbi.nlm.nih.gov/articles/PMC524850) | height for a width goes as (E / rho g)^(1/3) d^(2/3) | SEARCH |
| [Crook, Ennos and others on buttresses](https://pmc.ncbi.nlm.nih.gov/articles/PMC2634430) | planks work in tension, larger on the side away from the lean | SEARCH |
| [Rowe and Speck on climbers](https://pmc.ncbi.nlm.nih.gov/articles/PMC2685309) | young shoots stiff, old lianas limp: a stiff length, then a rope | SEARCH |
| [Heavy elastica between supports](https://arxiv.org/pdf/2506.11875) | outside a thin layer at the hold, a slung stem is a catenary | SEARCH |
| [Runions and others 2007](https://www.algorithmicbotany.org/papers/colonization.egwnp2007.pdf) | growth of crowns, in `living-ground` | SEARCH |
| [Oliveira and others 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4382382) | fungi glow by the clock, more at night | SEARCH |
| [Fungal oxyluciferin and spectra](https://pmc.ncbi.nlm.nih.gov/articles/PMC5406138) | all known glowing fungi peak at 520 to 530 nm | SEARCH |
| [Latz laboratory, dinoflagellates](https://latzlab.ucsd.edu/?p=1149) | blue flash near 475 nm on touch, by rate of strain | SEARCH |
| [Jacquemoud and Baret 1990](https://www.ipgp.fr/~jacquemoud/publications/jacquemoud1990.pdf) | light through a leaf from its pigments | SEARCH |
| [Chen, Ciarletta and Dai 2021](https://link.aps.org/doi/10.1103/PhysRevE.103.022412) | cap shape as growth of a bent sheet: our `lift` and `turn` | SEARCH |
| [Iapichino and others 2019](https://arxiv.org/pdf/1904.08127) | gill spacing set by how far a spore is thrown | SEARCH |
| [Fischer and Money](https://www.davidmoore.org.uk/Assets/Printed_documents/my_reprints/1996_Moore_inside_developing_mushroom.pdf) and Moore | gills of several lengths fill the ring; up to 20 times the area | SEARCH |
| [Turbulent jets, breakup](https://arxiv.org/pdf/2411.05426) | length to breakup grows with speed | SEARCH |
| [Villermaux and Bossa 2009](https://www.nature.com/articles/nphys1340) | drops over 6 mm burst in air | SEARCH |
| [Raindrops in other atmospheres](https://arxiv.org/pdf/2102.09570) | drop size and fall speed by pull and air | SEARCH |
| `cloud/rivers-lakes`, `Drop` | water followed by the moment it left the lip; sheet parts near 6 q^0.32 m | READ |
| [Brandt 1990, rigid levitation](https://ntrs.nasa.gov/api/citations/19920012392/downloads/19920012392.pdf) | a pinned superconductor hangs still, stable in every direction and tilt | SEARCH |
| [Peytavie and others 2009, Arches](https://perso.liris.cnrs.fr/egalin/Articles/2009-arches.pdf); [Paris and others 2020](https://hal.archives-ouvertes.fr/hal-02926218v2/file/2020-rocks-author.pdf) | overhangs need a solid, not a height map; rock as blocks | SEARCH |
| [Wrenninge and others, Oz](https://fpsunflower.github.io/ckulla/data/oz_volumes.pdf) | several weaker, softer orders of scattering stand for the rest in fog | SEARCH |
| [Bitterli and others 2020](https://cs.dartmouth.edu/~wjarosz/publications/bitterli20spatiotemporal.html) | thousands of lamps by resampling; reported 3.4 million emitters under 50 ms | SEARCH |
| [Van Muijden 2017](https://www.guerrilla-games.com/media/News/Files/GDC2017_VanMuijden_GPUBasedProceduralPlacementInHorizonZeroDawn.pdf) | placing 100 000 plants by rule on the card, about 0.25 ms | SEARCH |
| [Hecker and others 2008](https://www.chrishecker.com/Real-time_Motion_Retargeting_to_Highly_Varied_User-Created_Morphologies) | gait from the number and length of legs | SEARCH |
| [Sims 1994](https://www.cs.swarthmore.edu/~meeden/DevelopmentalRobotics/sims.pdf) | bodies as instructions that can be reused | SEARCH |
| [Alexander; Donelan and Kram 1997](https://www.sfu.ca/locomotionlab/assets/dynsimwalk1997.pdf) | walking speed by v2 / g h, across size and gravity | SEARCH |
| [Ferwerda and others 1996](https://en-cg-web.coecis.cornell.edu/pubs/1996/FPSG96.pdf) | what the eye does in the dark. Not used: the night pictures are a camera's | SEARCH |
| [A film's jungle, trade press](https://www.cgw.com/Publications/CGW/2009/Volume-32-Issue-12-Dec-2009-/CG-In-Another-World.aspx) | plants grown by rule, up to a million faces; volumes for depth. Method only; no form was taken | SEARCH |

**What was not found:** a measured brightness for glowing fungi in absolute units. Ours is OURS.
