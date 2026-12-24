# Atlas of worlds

Invented worlds as plain records of the shared system: 64 quiet ones, 64 strange by known physics, 64 at the limits of life, 64 carried by a civilisation. Look at [index.html](index.html) first. Records and tools: `photoreal/tools/objects/worlds/`. Sketches: branch `cloud/world-atlas-images`. Ideas thrown away: [ideas.md](ideas.md).

Nothing here is a render. The sketches are flat colour drawings made from the numbers in a record; the makers named in each record would have to build the place.

## The record

One JSON file for each world, in `records/`. Types and comments: `record.ts`. In short:

| Block | Holds |
|---|---|
| name, title, seed, group, honesty, sources | who it is, and how far to trust it |
| `idea` | the one bold idea, in a sentence |
| `body`, `stars`, `host`, `moons`, `rings` | mass, size, spin, tilt, age, inner heat, light thrown back; what it circles and what circles it |
| `air`, `T`, `swing`, `wind`, `liquid` | what one stands in |
| `ground`, `weather`, `sky` | in words |
| `life`, `people` | or null. Off by default: `shown(world)` gives neither unless `imaginedLife`, and for builders also `imaginedPeople`, are on |
| `see`, `later`, `stand` | what the eye finds first, what one learns later, where and when to stand |
| `look` | parts by name with size and number, for the sketch and as a first word to the makers |
| `uses`, `needs`, `lends` | shared makers; what does not exist yet (empty: we know of nothing beyond the makers named); what others may borrow |
| `asks` | what each part needs around it when it is lent |
| `broken` | rules it breaks openly: the invented part |

**Fields taken over:** `name seed T swing wind locked stars day` from alien-lands `World`; `title` and `idea` (there `cause`) from wild-worlds; `tilt ecc teff cover` from planet-climate `Rec`; `chem` and `feeds` from other-life. **Added:** group, honesty, sources, host and moons as numbers, inner heat, see, later, stand, look, asks, broken, and the foods wind, tide, nuclear, radiation, spin and made. Units are everyday ones (Earth masses, hours, C, bar); `adapt.ts` turns a record into the SI records of those jobs and lists what it had to guess. This was tested for finite numbers only; no other job's program has been run on them.

**Chemistries.** `chem.json` copies the eight rows of other-life and proposes thirteen more in the same form, marked `worlds`. other-life owns the table; when the branches meet, the copies go.

**Honesty.** *Ordinary*: seen, or nearly so. *Plausible*: nothing we know is against it. *Speculative*: a named source argues for it. *Invented*: ours alone, and `broken` says which part.

## What the checker works out

`node check.ts` for all, `node check.ts whist` for one with its numbers.

- age of star against age of world; year; gravity; density for what it is made of; whether spin throws the ground off; Roche limit and reach of the host for moons; whether one face should be held;
- warmth without a greenhouse, the depth of air the stated warmth asks for, and the most such air could give (rule of thumb of ours, set by Earth, Venus, Mars and Titan, all four in the tests);
- whether the air leaks away; whether the liquid is liquid at that pressure; height of the tide; width of sun and host in the sky;
- whether the chemistry suits the place, and whether food covers the upkeep of the life claimed;
- waste heat of builders against daylight; metal without oxygen enough for a flame;
- form: short name, no long text, no words for show, a source where one is due, names, seeds and ideas never shared.

A fault must be mended or owned in `broken`; owning a break that is none is also a fault. The checker does **not** know: optics (a judge found that a world with "knife-sharp" shadows under a white dwarf was wrong, and the sun's width it had already printed proved it), weather, chemistry of the ground, strength of living matter, or whether a place set in a cloud, a ring or a built thing is sound. For foods without a law (field, charge, radiation, brine and others) it takes the record's own word and remarks on it.

## The spread as reached

Planned: 64 of each group. Reached:

<!-- spread -->
| Group | Worlds | ordinary | plausible | speculative | invented | with life | with builders |
|---|---|---|---|---|---|---|---|
| quiet | 64 | 25 | 39 | 0 | 0 | 38 | 0 |
| strange | 64 | 6 | 50 | 3 | 5 | 5 | 0 |
| life | 64 | 1 | 25 | 20 | 18 | 64 | 0 |
| people | 64 | 0 | 42 | 18 | 4 | 54 | 64 |

- Bodies: planet 207, moon 17, small 12, built 8, giant 7, cloud 2, ring 2, star 1.
- First light: orange dwarf 104, sun 100, white star 30, red dwarf 8, no star 6, neutron star 3, black hole 2, blue star 1, red giant 1, young star 1; with a second sun 9.
- Without air (under 1 mbar): 31. Open liquid other than water or brine: 12.
- Life by chemistry: water-carbon 147, electride 2, peroxide 2, spar 2, acid 1, chlorine 1, flame 1, melt 1, para 1, persist 1, storm 1, vigil 1. By food: light 142, redox 5, heat 4, charge 3, brine 2, radiation 2, field 1, made 1, tide 1.
- Builders: living 52, gone 8, leaving 3, asleep 1.
- A rule broken openly: 44 worlds. Something named that does not exist yet: 128.
<!-- /spread -->

## Add one

1. Look through the index for a twin.
2. Copy the nearest record, or write a few codes for `short.ts` (`P1.1 d25 t19` is a planet of 1.1 Earths with a 25 h day and 19 degrees of tilt; the head of the file lists them all) and run `node short.ts my.mjs`, where the file is `export default w => { w('Name', 'quiet', 'plausible', 'A title', { ... }); }`. If the star is given without a distance, the world is put where its warmth comes out right.
3. `node check.ts name`; mend.
4. `node index.ts`, `node readme.ts`, `node sketch.ts out`, `node --test tests/*.test.ts`.

## What can be remixed

`node mix.ts lend whist grit life`, `node mix.ts blend haar beck 0.4`, `node mix.ts sheet out.svg 24`, `node mix.ts count 2000`.

- **Parts that can be lent:** life, people, sky, air, ground. `lends` names finer things in words (a dew line, a hanging hall); those are not yet cut out as parts.
- **Numbers that may vary:** mass, size, day, tilt, pressure and warmth, moved between two records of one kind. Star, orbit and age follow; they are solved again, not blended.
- After a loan the tool moves what has room to move (orbit, warmth, pressure, amount of life, a moon's distance) and writes each move down.

<!-- mixes -->
Of 2 000 mixes drawn by seed 7, 1495 hold (75 in 100).

| Part lent | Hold | Tried |
|---|---|---|
| life | 241 | 341 |
| people | 192 | 314 |
| sky | 300 | 320 |
| air | 234 | 345 |
| ground | 255 | 329 |
| numbers | 273 | 351 |
<!-- /mixes -->

How this came about: with physics alone 1 737 of 2 000 held, but that let nonsense through, such as the pavement of a ring on a gas giant. With `asks` in the records 1 336 held. Then the records were mended (life that brings its own walls may keep them in air; a part's range always includes its own home) and the tool was taught to step to where the ranges of all parts meet. That raised the share to the one above. Part of the gain is therefore a kinder tool, not better records.

The sheet of 32 (seed 24, `mixes.png`) is unpicked. Good: an iceberg town on the grassland of the memory eaters (Keepsake and Thaw), a riverside of plank houses waiting for the morning stream (Beck and Stilt), the comet fair under a violet sky (Decoy and Fair). Poor: most loans of a sky or a ground change the picture and lose the idea of the host; the words of the host are not rewritten; "holds" means it could stand, not that it is worth seeing.

**Still one-offs:** every sentence. The bold idea of a world lives in words, and only `needs` says what a maker would have to learn.

## Worth building first

Twenty-four in `order.json` and at the top of the index, by wonder against what is still missing, easy ones early, nine of them quiet. This order is a judgement made by the author after reading a fresh judge's list of places to visit; nothing was built to test it.

## How the ideas were tested

One twin hunt over the whole list and one judgement of taste, by two fresh readers, led to 38 replacements (about 35 weak, doubled or too near a known novel, the rest physics) and to some 60 changed sentences and labels. A third reader went over the new list, found no idea told twice outright, and some twenty slips in physics or wording, since mended.

That reader also named echoes that still stand, none bad enough to replace: Pock and Skylight, Muff and Stoke, Dimple and Topsy, Gemel and Tipple, Nod and Umbrage, Haar and Selvage, Corrie and Skerry, Lull and Gasp, Reckon and Warren, Persist and Reel, Ponder and Twotime, Herbal and Parley. If worlds are to be swapped again, begin with the first of each pair.

Ideas kept though a known work has something like them, with forms and names of our own: Abed (a people that sleeps through a long winter), Daylong (very short lives), Howdah (gardens on beasts), Turncoat (tree and animal as one life), Keg (a wild ship), Mull (a mind of shells), Unlit and Breach. No creature, name or scene was taken.

## What is weak

- **Sources were read as search summaries only**, never in full, and those marked PRIOR come from memory. `taken` is what we used, not a quotation.
- **Quiet worlds lean on Earth, Mars and the moons of our giants.** That was asked for, but a dozen of them (Gloam, Sough, Marl, Cushion, Colonnade, Berg) are a known thing carried further, not a new one.
- **The spread is narrower than it sounds.** Four in five are planets, and over half of all worlds carry water-and-carbon life fed by light. Doubles, small bodies and places that are no planet are few.
- **Animals are thin.** Body plans are half a line; many are grazers with a hunter behind them. The sketches draw them from a handful of outlines, so two worlds may show the same beast.
- **The sketches** say what is where. Beauty is not in them; night scenes and caves are hard to read, and an idea that is a sound, a smell or a slow change cannot be seen at all.
- **Red dwarfs are too few** for a true sky, because a warm planet there keeps one face to its star and that idea was already taken by Vesper and Limn.
- **Prose:** many entries end on a short dry last line. A judge called it a tic; it was thinned, not cured.
- **Fewer raw ideas than asked in the first round:** see `ideas.md`.

## Sources

SEARCH: seen as a summary. PRIOR: from memory, no page seen.

<!-- sources -->
78 entries, 57 named by at least one world.

| Key | Source | Taken | Label |
|---|---|---|---|
| lingam-subsurface | [Lingam, Loeb: Subsurface exolife (2017/2019)](https://arxiv.org/abs/1711.09908) | energy, not water, is what life under ice lacks | SEARCH |
| stevenson99 | [Stevenson: Life-sustaining planets in interstellar space (1999)](https://www.nature.com/articles/21811) | thick hydrogen keeps a lost planet warm (as used by wild-worlds) | SEARCH |
| coldsuper | [Mol Lous and others: Long-term liquid water under primordial atmospheres (2022)](https://www.nature.com/articles/s41550-022-01699-8) | 1 to 10 Earths, 100 to 1000 bar of hydrogen, thousands of millions of years | SEARCH |
| hycean | [Madhusudhan, Piette, Constantinou: Habitability and biosignatures of Hycean worlds (2021)](https://arxiv.org/abs/2108.10888) | sea under hydrogen, wide warm zone | SEARCH |
| drake | [Neutron star life, encyclopedia page on Drake 1973](https://daviddarling.info/encyclopedia/N/neutronstarlife.html) | bound nuclei, fast lives, half in jest | SEARCH |
| strings | [Anchordoqui, Chudnovsky: Can self-replicating species flourish in the interior of a star? (2020), press page](https://phys.org/news/2020-09-life-stars.pdf) | knots on strings as copied pattern | SEARCH |
| aestivation | [Sandberg, Armstrong, Cirkovic: That is not dead which can eternal lie (2017)](https://arxiv.org/abs/1705.03394) | sleep until it is cold and thinking is cheap | SEARCH |
| dyson79 | [Dyson: Time without end (1979), as told in the paper above](https://ar5iv.arxiv.org/html/1705.03394) | ever longer sleep on a finite store | SEARCH |
| submoon | [Kollmeier, Raymond: Can moons have moons? (2019)](https://ar5iv.labs.arxiv.org/html/1810.03304) | 10 km bodies round 1000 km moons on wide paths | SEARCH |
| rockrain | [Nguyen, Cowan, Banerjee, Moores: Modelling the atmosphere of lava planet K2-141b (2020)](https://arxiv.org/pdf/2010.14101.pdf) | rock vapour, supersonic wind, rock rain | SEARCH |
| deepslow | [Jorgensen and others on life under the sea floor, review](https://link.springer.com/article/10.1038/nrmicro2939) | cells renewed in hundreds to thousands of years | SEARCH |
| redclay | [Roy and others 2012, news page](https://www.nature.com/doifinder/10.1038/nature.2012.10669) | breath too slow to measure but by geology | SEARCH |
| radiolysis | [Atri and others: Radiolysis for microbial metabolism (2022)](https://arxiv.org/pdf/2207.14675) | cosmic rays as food just under a surface | SEARCH |
| audax | [Desulforudis audaxviator, page](https://microbewiki.kenyon.edu/index.php/Desulforudis_audaxviator) | one species alone on radioactive decay | SEARCH |
| liquidbrains | [Sole, Moses, Forrest: Liquid brains, solid brains (2019)](https://pubmed.ncbi.nlm.nih.gov/31006374/) | minds without fixed wiring | SEARCH |
| stellarengine | [Stellar engines, page (Shkadov, Caplan, Svoronos)](https://en.wikipedia.org/wiki/Stellar_engine) | a mirror or a jet that tows a star | SEARCH |
| feinshap | [Feinberg, Shapiro: Possible forms of life in environments very different from the Earth](https://www.cambridge.org/core/books/extraterrestrials/possible-forms-of-life-in-environments-very-different-from-the-earth/23E92A55508492988AC32F6AC6BFAC44) | life as ordered flow of energy in any matter | SEARCH |
| habitats | [Wordsworth, Cockell: Self-sustaining living habitats in extraterrestrial environments (2024)](https://arxiv.org/abs/2409.14477v1) | grown walls that hold air and warmth in space | SEARCH |
| dysontree | [Dyson tree, page](https://en.wikipedia.com/wiki/Dyson_tree) | a tree rooted in a comet | SEARCH |
| centauri-dyson | [Centauri Dreams on Dyson and warm-blooded plants](https://www.centauri-dreams.org/?p=28321) | leaves with mirrors far from a sun | SEARCH |
| seager-venus | [Seager and others: The Venusian lower atmosphere haze as a depot for desiccated microbial life (2021)](https://arxiv.org/abs/2009.06474) | spores that wait below the cloud and ride up | SEARCH |
| whitedwarf | [Whyte and others: Potential for life on Earth-like planets orbiting white dwarfs (2024)](https://arxiv.org/abs/2411.18934v1) | 0.012 au, 7 thousand million years, light enough for leaves | SEARCH |
| pulsar | [Patruno, Kama: Neutron star planets (2017), news page](https://www.cam.ac.uk/research/news/habitable-planets-could-exist-around-pulsars) | thick air as a shield | SEARCH |
| rose17 | [Rose, Cronin, Bitz: Ice caps and ice belts (2017)](https://doi.org/10.3847/1538-4357/AA8306) | beyond 55 degrees of tilt the ice may lie on the equator | SEARCH |
| highecc | [Superhabitability of high-obliquity and high-eccentricity planets (2023)](https://arxiv.org/pdf/2303.02188) | strong seasons can feed more life | SEARCH |
| miller | [Schnittman: Life on Miller's planet (2019)](https://arxiv.org/abs/1910.00940) | sky light raised by a black hole | SEARCH |
| blacksun | [Opatrny, Richterek, Bakala: Life under a black sun (2017)](https://arxiv.org/abs/1601.02897v2) | a hot sky and a cold sun give work as well | SEARCH |
| blacksun2 | [Bakala and others: Habitable zones around almost extremely spinning black holes (2020)](https://arxiv.org/abs/2001.10991v1) | at least 1.6e8 Suns | SEARCH |
| purple | [DasSarma, Schwieterman: Early evolution of purple retinal pigments (2018)](https://arxiv.org/pdf/1810.05150) | purple cells before green ones | SEARCH |
| schulze | [Schulze-Makuch, Irwin: Life in the Universe, book](https://link.springer.com/book/10.1007/978-3-540-76817-3) | heat, salt, pressure, fields and motion as food | SEARCH |
| thermosynth | [Muller, Schulze-Makuch: Thermal energy as a source for life (2006)](https://link.springer.com/content/pdf/10.1007/s11084-005-9003-4.pdf) | cells that ride between hot and cold | SEARCH |
| ghat | [Wright and others: The G infrared search (2014)](https://www.arxiv.org/abs/1408.1133) | builders seen by waste heat | SEARCH |
| osmanov | [Osmanov: On the search for artificial Dyson-like structures around pulsars (2015)](https://arxiv.org/abs/1505.05131v3) | a ring in the beam, not a shell | SEARCH |
| silurian | [Schmidt, Frank: The Silurian hypothesis (2018)](https://arxiv.org/abs/1804.03748v1) | industry leaves a thin odd layer | SEARCH |
| crystals | [Schulman, Winfree: How crystals that sense and respond could evolve](https://resolver.caltech.edu/CaltechAUTHORS:20111020-140158137) | crystal layers as genes | SEARCH |
| cairnssmith | [Cairns-Smith, page](https://en.wikipedia.org/wiki/Graham_Cairns-Smith) | clay first, carbon later | SEARCH |
| oxygen | [Balbi, Frank: The oxygen bottleneck for technospheres (2023)](https://arxiv.org/abs/2308.01160v1) | no open flame under 18 parts in a hundred | SEARCH |
| stern | [Stern on civilisations under ice (2017), page](https://www.space.com/38577-fermi-paradox-alien-life-buried-oceans.html) | a people with a ceiling | SEARCH |
| cable | [Meysman and others: Conductive fibres in cable bacteria (2019)](https://www.nature.com/articles/s41467-019-12115-7) | life as centimetres of wire | SEARCH |
| quartz | [Grant and others: Quartz clouds in WASP-17b (2023)](https://arxiv.org/pdf/2310.08637) | clouds of quartz crystals | SEARCH |
| corundum | [Armstrong and others: Variability of HAT-P-7b (2016)](https://arxiv.org/pdf/1612.04225) | clouds that may be corundum | SEARCH |
| magicisles | [Magic islands of Titan, news page](https://www.aol.com/news/magic-islands-saturn-moon-titan-194840116.html) | things that float for hours, then sink | SEARCH |
| sputnik | [McKinnon and others: Convection in Pluto's nitrogen ice (2016)](https://www.nature.com/articles/nature18016) | ice cells tens of km wide, renewed in a million years | SEARCH |
| planetmind | [Frank, Grinspoon, Walker: Intelligence as a planetary scale process (2022)](https://www.cambridge.org/core/product/5077C784D7FAC55F96072F7A7772C5E5) | knowing held by a whole world | SEARCH |
| agn | [Lingam, Ginsburg, Bialy: Active galactic nuclei, boon or bane (2019)](https://arxiv.org/pdf/1903.09768) | leaves lit by a galaxy's core | SEARCH |
| globular | [Di Stefano, Ray: Globular clusters as cradles of life (2016)](https://ar5iv.arxiv.org/html/1601.03455) | a crowded sky, short hops | SEARCH |
| solvents | [Bains, Petkowski, Seager: Alternative solvents for life (2024)](https://arxiv.org/pdf/2401.07296) | acid good, liquid CO2 open, very cold liquids poor | SEARCH |
| acid | [Bains and others: Evaluating sulphuric acid (2021)](https://dspace.mit.edu/handle/1721.1/133191) | the strongest rival of water | SEARCH |
| soda | [Natrocarbonatite, page](https://en.wikipedia.org/wiki/Natrocarbonatite) | lava at 500 to 600 C, black, then white | SEARCH |
| oklo | [Oklo, page](https://en.wikipedia.com/wiki/Oklo_Mine) | sixteen natural reactors run by groundwater | SEARCH |
| graeber | [Wengrow, Graeber: Farewell to the childhood of man (2015)](https://discovery-pp.ucl.ac.uk/id/eprint/1468427/1/FINAL-Wengrow%26GraeberJRAI.pdf) | peoples who change their order with the season | SEARCH |
| termites | [Martin and others: A vast 4000-year-old pattern of termite mounds (2018), news page](https://news.mongabay.com/2018/11/these-4000-year-old-termite-mounds-are-visible-from-space-and-still-in-use) | 200 million mounds by rule, no plan | SEARCH |
| khipu | [Khipu, page](https://www.worldhistory.org/quipu/) | records in knots | SEARCH |
| matrioshka | [Bradbury: Matrioshka brains (1999)](https://www.gwern.net/doc/ai/scaling/hardware/1999-bradbury-matrioshkabrains.pdf) | shells that think on each other's waste heat | SEARCH |
| starlift | [Star lifting, page (Criswell)](https://en.wikipedia.com/wiki/Star_lifting) | a star mined through its poles | SEARCH |
| astroeng | [Astronomical engineering, page (Birch and others)](https://www.wikipedia.org/wiki/Astroengineering) | floors held up over a giant, moved planets | SEARCH |
| nacre | [Nacreous clouds, WMO cloud atlas](https://cloudatlas.wmo.int/en/nacreous-clouds.html) | colour from small even ice | SEARCH |
| specbio | [Speculative evolution, page](https://en.wikipedia.com/wiki/Speculative_biology) | the method: world, then ways to live, then families | SEARCH |
| umwelt | [Yong on animal senses, interview](https://www.npr.org/2022/06/21/1105793891/ed-yong-an-immense-world-animal-senses) | each animal in its own bubble of sense | SEARCH |
| dissipate | [England and others in review, Nautilus](https://nautil.us/how-do-you-say-life-in-physics-235839/) | order driven by flow | SEARCH |
| coorbital | [Raymond and others: Constellations of co-orbital planets (2023)](https://arxiv.org/pdf/2304.09209) | up to 24 Earths on one path | SEARCH |
| rubble | [Bennu's surface, OSIRIS-REx](https://pmc.ncbi.nlm.nih.gov/articles/pmid/35857450) | gravel held by almost nothing | SEARCH |
| shoreline | [Zahnle, Catling: The cosmic shoreline (2017)](https://arxiv.org/abs/1702.03386) | which bodies keep air | SEARCH |
| nematophyte | [Retallack: Ordovician to Devonian lichens and nematophytes](https://blogs.uoregon.edu/gregr/files/2022/02/Retallack-2022-age-of-lichens.pdf) | before trees, other towers | SEARCH |
| hotice | [Hernandez and others: Salt through high pressure ice (2022)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9213484) | the ice floor of a deep sea lets salt through | SEARCH |
| crystaldwarf | [A white dwarf starts to crystallise, news page](https://www.universetoday.com/articles/a-white-dwarf-is-starting-to-crystallize-into-diamond) | dead stars set from the middle | SEARCH |
| ecodust | [Tsytovich and others 2007, as used by other-life](https://iopscience.iop.org/article/10.1088/1367-2630/9/8/263/meta) | wound strings of charged dust | SEARCH |
| sagan76 | [Sagan, Salpeter: Particles, environments and possible ecologies in the Jovian atmosphere (1976), as used by wild-worlds](https://ntrs.nasa.gov/citations/19760019038) | sinkers, floaters, hunters | SEARCH |
| loeb14 | Loeb: The habitable epoch of the early Universe (2014) | the sky itself at 0 to 100 C, 15 million years after the start | PRIOR |
| torus | Sandberg: Torus-Earth, essay (2014) | a ring-shaped planet is allowed by physics, though nothing would make one | PRIOR |
| synestia | Lock, Stewart: The structure of terrestrial bodies: synestias (2017) | a planet knocked into a spinning ring of rock vapour | PRIOR |
| peroxide | Houtkooper, Schulze-Makuch: A possible biogenic origin for hydrogen peroxide on Mars (2007) | cells with peroxide in their water | PRIOR |
| chlorine | Haas: The potential feasibility of chlorinic photosynthesis on exoplanets (2010) | leaves that split salt water for chlorine | PRIOR |
| arnold | Arnold: Transit light-curve signatures of artificial objects (2005) | shaped screens as signals | PRIOR |
| silenttrade | Silent trade, anthropology (Herodotus, Grierson 1903) | two peoples barter without meeting | PRIOR |
| topopolis | Gunkel: Topopolis, 1970s | a spinning tube without end round a star | PRIOR |
| hallett | Hallett, Mossop: Production of secondary ice particles (1974) | ice that breeds by splinters | PRIOR |
| kipping | Kipping: The halo drive and self-lensing binaries, various | a dark companion that magnifies its star | PRIOR |
<!-- /sources -->
