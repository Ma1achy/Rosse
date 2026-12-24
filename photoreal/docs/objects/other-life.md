# Other life

Living things on chemistries that are not water and carbon. Code: `photoreal/tools/objects/other-life/`, and one new growth module, `photoreal/tools/objects/life-core/accrete.ts`. Pictures and clips: branch `cloud/other-life-images`.

**Labels.** SEARCH: only a search summary was seen. COUNTED: by our own code. DERIVED: arithmetic here. PRIOR: memory. OURS: our choice. No source was read in full: the network refused the paper sites that were tried, so nothing is marked READ.

## 1. In short

1. **One table of chemistries** (`chem.ts`): solvent, heat and pressure range, food, building stuff, speed of living. `fit(chemistry, place)` answers yes, or the reason why not. All of it sits behind `imaginedLife`, off by default; off, only water and carbon is asked.
2. **A dead world stays dead.** Two test places have no life on any row (test).
3. **Eight kinds**, each a row of number ranges. A species is one seed. `grow()` never sees the name of a kind (test).
4. **Colour has a cause**: heat by Planck's law, pigments and free electrons by wavelength, oxide and wing films by interference, silica and wax by scatter.
5. **Nothing has run on a graphics card.** The pictures come from our path tracer. Section 8 gives counts, not times.
6. **Most scientists would call all of this unlikely.** The main review of silicon life says so, and a second one says the same of cold solvents. Section 3 keeps known, guessed and invented apart.

## 2. The table

| Row | Solvent | Body, K | Pressure, bar | Eats | Leaves | Speed beside a warm animal |
|---|---|---|---|---|---|---|
| silicone | silicone oil | 330 to 640 | .05 to 300 | reduced rock gas, light, heat | silica, drawn out hot | 1.6 |
| sulphur | liquid sulphur | 392 to 700 | .0002 to 180 | heat, sulphur gases | needles of sulphur | .8, and near 0 above 440 K |
| electride | ammonia | 196 to 330 | .06 to 100 | difference in charge, metals | rust, foil | .35 |
| methane | liquid methane | 91 to 118 | .1 to 40 | acetylene with hydrogen | methane, tar | .004 |
| spar | strong brine | 255 to 400 | .01 to 500 | strong brine, heat | clay, iron | .00002 |
| dust | none | 3 to 1500 | under 2e-6 | charge | worn grains | .5 |
| dense-gas | carbon dioxide over 304 K | 305 to 420 | 74 to 900 | light, chemistry, heat | tar | 60 |
| water-carbon | water | 258 to 395 | .006 to 1100 | light, chemistry | - | 1 |

All speeds and most limits are OURS. The boiling point moves with pressure by Clausius and Clapeyron. Speed falls with cold by Arrhenius' law and goes with mass to the power -1/4 (SEARCH).

## 3. Known, guessed, ours

| Kind | Known | A published guess | Ours |
|---|---|---|---|
| **Kiln**: walker that grows glass chimneys (silicone, lava shore) | silicone rubber works from about 150 K to over 570 K; sponges and diatoms build with silica | silicon beside carbon as a building atom; the same review finds silicon-led life unlikely | it burns silicon-rich gas at its pores and draws the melted silica out as tubes |
| **Reef**: rooted glass (silicone, lava shore) | glass sponges build tall lattices of silica | - | the leavings of generations, still growing at some tips |
| **Brim**: slumped arms round a vent (sulphur) | sulphur melts at 388 K, is thin to 432 K, then thick as tar and dark red | liquid sulphur as a solvent: too little is known to judge | it lives in that narrow band, under scabs of its own crystal, and is a statue at night |
| **Clang**: plated walker with aerials (electride) | alkali metal in ammonia gives free electrons: blue when thin, bronze when strong; an oxide film grows with voltage; some fish sense by weak fields; one snail has iron sulphide scales | ammonia as a solvent | nerves of free electrons; each plate shows the voltage it was laid with |
| **Mast**: rooted aerials (electride) | an aerial with parts in a constant ratio works over a wide band | - | it stands across the ground's own current and feeds on the difference in charge |
| **Tallow**: sails of wax (methane) | acetylene with hydrogen gives 334 kJ a mole; vinyl cyanide is in Titan's air | life breathing hydrogen; skins of vinyl cyanide; a later review calls cold solvents extremely implausible | thin sails up to 34 m that comb food from the air |
| **Thicket**: crystals that walk (spar) | brine pockets creep through salt by dissolving one side and laying down the other, .1 to 30 m a year | minerals as the first genes (PRIOR) | it grows at its front, is eaten at its back, and leaves an etched trail |
| **Rope**: wound charged dust (dust) | charged dust forms crystals in plasma; dust is lifted by charge on the Moon | strings that wind, split and copy, by computer only; a co-author would not call it life | ropes 60 to 420 m long at the edge of the air, grazing on meteor dust |
| **Fly**: film-winged fliers (dense-gas) | over 304 K and 74 bar carbon dioxide is one dense fluid that dissolves oils | life in it | a whole life in minutes; wings are glass films 40 to 570 nm thick |
| **Moor**: one body that is the land (silicone) | - | - | 520 m long, with pores that breathe and a coat of drawn glass that passes for grass |

Ideas from the brief that were changed: glass-shedding silicon life, sulphur that freezes, metal with aerials, thin cold life, walking crystal, charged dust, a body as land. Our own: burning at the pores as the reason for hot glass tips; the narrow band of thin sulphur as the reason for its habits; free electrons as blood and voltage as colour; masts with parts in a constant ratio; combs on the sails; the etched trail; noctilucent ropes; film-winged fliers; glass grass.

## 4. Sources

The search tool returned summaries; the paper sites that were tried (PubMed Central, arXiv) are not open to this machine.

| Source | Used for |
|---|---|
| [Petkowski, Bains and Seager 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7345352) | silicon as a building block; that it is unlikely to lead |
| [Bains and others 2024, solvents](https://arxiv.org/abs/2401.07296) | which solvents could serve; sulphur unknown, cold ones very unlikely |
| [Bains and others 2021, sulphuric acid](https://dspace.mit.edu/handle/1721.1/133191) | the strongest rival of water; not used for a kind here |
| [Stevenson, Lunine and Clancy 2015, news page](https://news.cornell.edu/node/284083) | skins that bend at 94 K |
| [Vinyl cyanide on Titan](https://astrobiology.nasa.gov/news/nasa-finds-moon-of-saturn-has-chemical-that-could-form-membranes/) | up to 2.8 parts in a thousand million |
| [Azotosome dynamics](https://pmc.ncbi.nlm.nih.gov/articles/PMC6981084) | stretch like that of our cell skins |
| [Hydrogen and acetylene on Titan](https://www.jpl.nasa.gov/news/what-is-consuming-hydrogen-and-acetylene-on-titan/) | food at 94 K, and why life is not the likely cause |
| [Tsytovich and others 2007](https://iopscience.iop.org/article/10.1088/1367-2630/9/8/263/meta) and [comment](https://physicsworld.com/a/helices-swirl-in-space-dust-simulations/) | helices of dust; not seen in a laboratory in this form |
| [Dust lifted by charge](https://pmc.ncbi.nlm.nih.gov/articles/PMC5933350), [spokes](https://arxiv.org/pdf/2205.07008) | grains under about 10 um |
| [Anchor spicules of glass sponges](https://aizenberglab.seas.harvard.edu/publications/new-functional-insights-internal-architecture-laminated-anchor-spicules-euplectella) | layers of silica round a core, thinner outward |
| [Glass sponge lattice](https://pmc.ncbi.nlm.nih.gov/articles/PMC4577155), [spicules as light guides](https://pmc.ncbi.nlm.nih.gov/articles/PMC373466) | crossed rods cemented by silica |
| [Diatom patterns](https://arxiv.org/pdf/2405.08496) | silica laid down round droplets |
| [Iron stalks of bacteria](https://pmc.ncbi.nlm.nih.gov/articles/PMC3105749) | threads of iron mineral as waste, 2.2 um an hour |
| [Scaly-foot snail](https://pmc.ncbi.nlm.nih.gov/articles/PMC6789796) | scales of iron sulphide in layers |
| [Electric fish](https://www.mcgill.ca/comp-sys-neuro-lab/files/comp-sys-neuro-lab/2007_chacron_scholarpedia.pdf) | sensing by a weak field of one's own |
| [Temper colours, Cambridge](https://www.phase-trans.msm.cam.ac.uk/2008/Oxide/Oxide.html), [NBS circular 630](https://nvlpubs.nist.gov/nistpubs/Legacy/LC/nbslettercircular630.pdf) | order of colours as a film grows: straw, purple, blue (test) |
| [Belcour and Barla 2017](https://hal.archives-ouvertes.fr/hal-01518344v2) | film colours in a reflection law at small cost |
| [Emissivity of basalt glass](https://hal-insu.archives-ouvertes.fr/insu-03718694) | it changes with heat and wavelength |
| [Liquid sulphur](https://arxiv.org/pdf/2311.04572), [its flow](https://www.aip.org/scilights/rheometric-measurements-of-molten-sulfur-might-lead-to-safer-transport) | .007 Pa s at 430 K, 92 at 460 K; yellow to dark red |
| [Ageing of silicone rubber](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11595879/) | heat it bears |
| [Brine pockets in salt](https://www.osti.gov/biblio/6764818) | how a crystal can walk |
| [Flow bands in volcanic glass](https://www.usgs.gov/observatories/yvo/news/rock-glass-and-flowbands-yellowstones-rhyolite-anatomy), [fire obsidian](https://www.gia.edu/gems-gemology/summer-2023-in-the-spotlight) | bands from folded skin; films 300 to 700 nm |
| [Gillooly and others 2001](https://pubmed.ncbi.nlm.nih.gov/11567137/) | pace of life by heat and mass |
| [Chiang, Kutz and Burley 2016](https://media.disneyanimation.com/uploads/production/publication_asset/153/asset/siggraph2016SSS.pdf) | random walks inside a body |

Not found: absorption of iron glass and wax in absolute units, and measured emissivity of sulphur. Ours are PRIOR.

## 5. How a body grows

- **`life-core` as it is** gives founding plans, kin, leg width by weight, gait, and flesh blended over bones. The two walkers use it unchanged.
- **`accrete.ts` is new**: hard parts that grow out of skin or ground. One record (`Deposit`): length, width, taper, sides, hollow, flare, growth bands, wander, coil, bend, forks (even or by a constant ratio), point, broken share, heat at foot and tip, film at foot and tip. Glass chimneys, aerials, blades, needles, grass and the scale post are all this one operator.
- **`bodies.ts`**: skin with relief over any bones, raised collars round whatever grows out, sails hung between spars, ground, stones.
- **Every solid is closed and wound outward** (test). Light enters these bodies, so an open or inside-out mesh gives a wrong picture. We made that fault: the first bodies looked like chalk.

## 6. How the light is worked out

`draw/` is a path tracer in Rust without packages. It shares the scene file, ray tree and noise filter of `living-ground/draw` and changes none of them.

| Matter | What is done | Exact or not |
|---|---|---|
| Glass, melt, gel, wax, spar | bent and mirrored at the border; loss and scatter inside; flow lines change the loss; real bubbles are real shapes | exact but for one step: the sun's straight path through a border is not bent, so there are no bright nets of light |
| Metal | film over metal, Airy's sum, five wavelengths a colour, both polarisations | exact for a flat film; index numbers PRIOR |
| Wings | the same film with air on both sides | as above |
| Heat | Planck's law at each point's own temperature, times 1 minus what it reflects; inside glass, by its loss | exact; the glow of a clear thin tip is weak, as it should be |
| Dust | scatter only, uneven, no border | overlapping strands add |
| Air | gas and haze by their depth; first scatter in closed form, the rest an even term | rough; twilight is a fit by eye (OURS) |

**Bands.** Matter is a rule from wavelength to loss, scatter and index. A band only picks three wavelengths: 610, 550, 465 nm; 1.05, .90, .78 um; 12, 10.5, 8.8 um. Shape does not change (test). In the thermal band glass, wax and sulphur are treated as dull skins with an emissivity, nearly all PRIOR.

## 7. Rounds

Each round's sheet is in `rounds/` on the picture branch.

| Round | Worst faults | What was changed |
|---|---|---|
| 1 | bodies like chalk; bright squares; forms full of spikes | faces turned outward; lone sparks held back before the filter; relief scaled to the limb it sits on |
| 2 | no faces; flat crust; seeds too alike | heat pits and a mouth; crust with its own slope; wider ranges |
| 3 | sails like maple leaves; sulphur like paint; ground with cliffs from a fault in the cell pattern | many-ribbed fans; scabs with melt in the cracks; pattern repaired |
| 4 | dust ropes among ring ice: black thorns and white blobs, three tries | **setting dropped**; the ropes moved to the edge of the air at dusk |
| 5 | saw edge on the moor; hard tops on smoke; threads too thick | one ground with blended tone; puffs that thin out; finer threads |
| 6 | dusty glass, no hot tips | clearer glass, tips at 1340 to 1520 K |
| 7, full size | hairs like noodles, feet like boots, flat night, two animals in one | fine hair, small feet, light from the giant planet, animals moved apart |

## 8. Cost

**Faces of one body** (COUNTED, mean of seeds 1 to 3, `node cost.ts`), by size on screen:

| Kind | Over 600 px | 150 to 600 px | 30 to 150 px | Near, MB |
|---|---|---|---|---|
| kiln | 635 k | 114 k | 17 k | 11.1 |
| reef | 276 k | 69 k | 7 k | 4.8 |
| brim | 137 k | 27 k | 6 k | 2.3 |
| clang | 220 k | 53 k | 20 k | 3.6 |
| mast | 18 k | 4 k | 3 k | .3 |
| tallow | 85 k | 25 k | 19 k | 1.5 |
| thicket | 95 k | 25 k | 16 k | 1.8 |
| rope | 1832 k | 191 k | 50 k | 31.2 |
| fly | 86 k | 36 k | 29 k | 1.4 |

**One full view at 3024 x 1890** (DERIVED from the above; not run): one animal near, four in the middle, forty far comes to 1.0 to 2.0 million faces, 45 instances of 64 bytes and 5 to 20 MB of meshes. Under 30 px a body should become a card or a point with its mean colour; that level is not built.

**One pixel** (estimates for a WebGPU version, not measured):

| Matter | Reads and steps | How to make it cheap |
|---|---|---|
| Film on metal or wing | 1 table read (angle by thickness, 64 x 256, 8 bytes, 128 kB), 1 read of the reflected scene | the table is Airy's sum done once a star and band |
| Clear glass | 2 borders: back depth from one extra pass, 1 read of the scene behind, 1 exponential, 2 noise reads for flow lines | under 40 px: one border, mean loss |
| Gel, wax, melt | 1 sun, 1 sky, 9 to 13 reads of a blurred light page, 1 thickness read | blur the body's own light page, not the screen |
| Scabs | 2 cell patterns and 5 octaves, 27 cell reads each | bake into the body's page |
| Heat | 1 read of a table by kelvin, 256 x 8 bytes | shared by all hot things |
| Dust rope | 8 to 16 steps in its sleeve | the present march; not the 390 threads drawn here |

**Known gap.** The three levels are chosen by hand in the scenes. No blend between them is built, so a pop has not been tested. The rope is far too dear as drawn.

## 9. What works, what does not

**Works**
- Silicone with glass on its back, scabbed sulphur, volt-coloured plates, wax sails and film wings read as living matter at full size.
- The table says no as well as yes, with the reason.
- The moor is a hill by visible light and an animal by heat. The kiln's heat pits and pores show only by heat.
- One new operator makes every hard part.

**Does not work yet**
- **Dust ropes** are the weakest kind: from afar like strange cloud, close up like scribble. They want a true volume, not threads.
- **Sameness**: seeds change size, legs, glass and colour, but most kilns and clangs still share one stance, a long-headed walker. New founding plans are needed.
- **Clang's head** is small and has little face.
- **Far hills** still show lines down steep faces: they are height maps.
- **Salt ground** has small dark pits that look punched. Tallow's shore is plain.
- **Moor**: its limbs read as spurs of rock from the side; the shape is clear only by heat.
- **Light**: no bright nets under glass, no colours split by glass, rough twilight.
- The noise filter softens fine ground, and leaves a thin grain on edges that are out of focus.

## 10. What the engine must build

| # | Piece | Exists | Missing | Inputs | Memory | Needed at | Cheapest / better |
|---|---|---|---|---|---|---|---|
| 1 | Table and `fit()` in the body record | `chem.ts`, `places.ts`, tests | link to the live climate map | heat, pressure, gases, solvents, ions | under 4 kB | all | per planet / per place |
| 2 | Heat table shared by all hot things | `planck` in `draw/src/stuff.rs` | the table | band | 2 kB | all | - |
| 3 | Film table | `airy3`, tests | the table and its read | band, index | 128 kB | over 30 px | metal only / wings too |
| 4 | Clear bodies | tracer | a pass for back depth; order of glass against glass | mesh, matter | one 16-bit target, 11 MB | over 40 px | one border / two |
| 5 | Light inside bodies | tracer | light page on the body, blurred by its free path | mesh page | 256 x 256 x 8 bytes, .5 MB each near body | over 100 px | wrapped light and thickness / page |
| 6 | Bodies as pages by size | three levels | choice by size on screen, blend, card for the far end | plan, seed | see section 8 | all | hard steps with overlap / smooth |
| 7 | Bones and growth over time | `pose`, `grow(t)` | skinning on the card; the thicket's births as instances | time, seed | 1 to 4 MB a near kind | near | - |
| 8 | Dust as a volume | - | helical density as a primitive of the march | line, winding, strands | 64 bytes a rope | all | sleeve / strands inside it |
| 9 | A body as land | `moorAt` | height and heat into the land pages; breath as a slow layer | bones | in page | all | still / breathing |

**Order:** 1, 2, 3, then 6, 5, 4, 7, 9, 8. The first three are small and also serve rocks, lava and beasts.

**For other jobs.** `accrete.ts` can grow horns, shells and spines for carbon animals. `cloud/wild-worlds`, `cloud/alien-beasts` and `cloud/motion` were not on the server when this began; walking here uses the gait of `life-core`, and should move to the shared motion system once it is there. Lava's cooling points come from `planet-lava`; `faults-and-fire` and `planet-geology` were read but not merged.
