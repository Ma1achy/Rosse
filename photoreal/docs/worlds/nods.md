Contains spoilers.

# Nods: small hidden winks

24 December 2026. Records and rule: `photoreal/tools/objects/nods/`. Drawings: branch `cloud/nods-images`. Nothing in the engine was changed; every picture is an offline drawing.

Sixty situations, proportions, numbers and small jokes for people who love science fiction and the history of science. Who knows, smiles; who does not, sees an odd and beautiful thing. **This page is the only place where a source is named.** Records, field guide and engine never name one, and a test looks for it.

**Labels.** COMPUTED: worked out and held by a test. COUNTED: by our tools on made-up worlds. JUDGED: by fresh readers, language models that saw nothing but the pictures. MEMORY: titles, names and years below were written from memory and not looked up; read them once against a source before they are printed anywhere. OURS: our choice.

## 1. The rule

`nods.ts`, 1 file, no imports but the disk.

- **Where.** A thing (galaxy, star, world, small body) is asked with its address as text, its kind and some plain facts. For each record that fits, chance = hash(world seed, record, address). It is there if the chance is under `rate x much`. If two would stand there, the one with the better chance does, so a thing never has more than one.
- **The same for everybody.** No stream, no order, no camera. Whole numbers and one division decide, so every machine agrees. Tested forwards, backwards and with the records shuffled.
- **One of a kind** (14 of them): a fixed row of candidate addresses is walked, and the first that fits is its home. Everybody walks the same row.
- **Place on a world.** Directions are tried in a fixed order until the ground agrees (slope, dry land, ice). After the last try it stays away. It never stands in the sea to be there at all.
- **Time.** `open` and `next` are formulas of the clock. Waiting, jumping and going back agree. 23 of the sixty have an hour, a season or a period; 4 cannot be made out in visible light.
- **Settings.** `on` (one switch: off asks nothing and changes nothing) and `much` (0 none, 1 as designed, 4 many). More only adds: what stands at 1 stands at 4. Nods with people or other life stay away unless `people`, `imaginedLife` or `imaginedPeople` is on.
- **How rare.** COUNTED: 1 world in 632 of a made-up mix carries one, with everything allowed. True shares depend on the real worlds; rates are OURS and are one number in each file.
- **Cost, ESTIMATE.** One hash of some 40 letters for each fitting record, once when a world is first made: under 60 hashes. Nothing on a frame.

## 2. The record

One plain file each, `records/<id>.json`: `on` (what can carry it), `one` or `rate`, `needs`, `where`, `when`, `bands`, `size_m`, `idea`, `parts` (its look, by name), `breaks` (the law it openly breaks, or null; 23 do), `guide`, `maker`, `numbers`, `vary`.

**Field guide.** A nod's page `hides` (docs/field-guide.md on its branch): no empty page, no hint, no missing count. When it is photographed the guide says the one dry sentence, as if it were nothing special.

**For the engine.** Look: a maker gets `numbers`, `parts` and `seedOf`; stuff and heat come from the shared materials, so every band works without extra care. A nod adds things to a place; it never moves a hill or a river, except the marks it is made of (prints, a notch, a hollow), which go to the ground map like any other mark. If the ground cannot hold it, it is not there.

## 3. The sixty

**W** drawn well, S drawn small.

| Id | Name | Size | How often | When | Bands | Built by | Nods to | Why it is not a copy |
|---|---|---|---|---|---|---|---|---|
| `one-lamp` | One lamp left on | between galaxies | one in the universe | 1 h in every 99.8 y | visible, near | stars-look | Asimov, The Last Question (1956), and older words about light | only the situation: one light after the dark. No machine, no words, no name. |
| `veiled-hollow` | The warm hollow | between galaxies | 1 in 5 000 | always | thermal | galaxy-census | Stapledon, Star Maker (1937); Dyson on artificial infrared sources (1960) | a pattern in light and heat, from the physics alone |
| `two-ends` | Two ends | galaxy | 1 in 2 000 | always | visible, near | settlements | Asimov, Foundation (from 1942) | two dots and an omission; no names, no history told |
| `slower-inward` | The slow middle | galaxy | 1 in 3 333 | always | radio, visible | space-builders | Vinge, A Fire Upon the Deep (1992) | a gradient one can measure; no zones are named or drawn |
| `twelve-rulers` | Twelve in a row | galaxy | 1 in 1 250 | all the time, by steps of 1 d | visible, near | stars-look | Henrietta Leavitt, who found this rule by 1912 | a law of nature shown at work; she is not named or pictured |
| `leaving-cloud` | The cloud that stopped | nebula | 1 in 50 000 | 30.1 d in every 99.8 y | every | nebula-shapes | Hoyle, The Black Cloud (1957) | a real globule with one wrong habit; it does not speak |
| `hooded-lamps` | Hooded lamps | star cluster | 1 in 1 000 | always | visible, radio | settlements | Liu Cixin, The Dark Forest (2008) | the manners of frightened people; no weapon, no speech, no plot |
| `missing-beats` | The beats left out | dead star | 1 in 500 | always | radio, xray | compact-objects | Sagan, Contact (1985); the first pulsars (1967) | primes as a sign are older than any book; here they are the silences |
| `one-burst` | Seventy-two seconds | deep sky | one in the universe | once, 72 s | radio | compact-objects | the strong signal of 15 August 1977 | one number from the history of listening; its print-out and its margin note are not shown |
| `afternoon-people` | An afternoon | dead star | 1 in 1 000 | 5 h in every 69.4 d | xray, ultraviolet | star-life | Forward, Dragon's Egg (1980) | speed of living is the idea; the marks, their growth and their end are ours |
| `outer-vault` | The outermost world | remnant | 1 in 50 | always | every | space-builders | Clarke, The Star (1955) | the kindness of burying a vault far out; nothing of what is in it, or of when its light was seen |
| `teapot` **W** | Too small to be seen | orbit | one in the universe | always | every | spacecraft | Bertrand Russell, Is There a God? (1952) | a thought experiment; the pot is our own shape, not the one known from computer pictures |
| `five-worlds` S | Five at one table | system | one in the universe | always | every | planetary | Klemperer on rosettes of bodies (1962); Niven used the idea in 1970 | the figure is celestial mechanics; number, faces and place are ours, and nobody is fleeing |
| `cup-orbits` | The nested system | system | one in the universe | always | every | planetary | Kepler, Mysterium Cosmographicum (1596) | a lovely wrong theory made right in one place; his engraving is not shown |
| `empty-orbit` | The planet that was worked out | system | 1 in 3 333 | always | visible, near | names-and-search | Le Verrier's Vulcan (1859), and how relativity removed it (1915) | history of science; the name is not used |
| `lines-not-there` S | Lines | world | 1 in 1 000 | always | visible, near | planet-surfaces | Schiaparelli and Lowell on the lines of Mars (1877 to 1908) | an honest trick of the eye, worked by optics; no real map is followed |
| `threes` | Something of threes | system | 1 in 200 000 | always | every | elements | Clarke, Rendezvous with Rama (1973) | a rock, not a cylinder, and nobody can go in; only the habit of threes |
| `fifth-berth` | The fifth | orbit | one in the universe | always | every | space-builders | Straczynski, Babylon 5 (from 1993) | a sum that does not come out; the station is from the shared maker and has no name |
| `far-garden` S | The last garden | orbit | one in the universe | always | every | plant-kinds | Trumbull, Silent Running (1972); Dyson's trees on comets | a care that outlasts its people; no ship, no domes on a truss, no small helpers |
| `parked-twelve` | Twelve in orbit | world | 1 in 2 500 | always | every | spacecraft | Clarke, 2010 (1982) | respect for a closed door; the warning itself is not given in any form |
| `cairn-line` | Each a year younger | system | 1 in 5 000 000 | 1 d in every 0.998 y | every | space-builders | von Neumann on machines that copy themselves (1948 to 1966) | the bare idea at the pace of moss; a heap, not a robot |
| `promised-comet` | Back when it was said | system | 1 in 3 333 | 57.9 d in every 76 y | every | elements | Edmond Halley's forecast (1705; seen again 1758) | said with respect, unnamed; grave and hill are ours |
| `scrape` | Paint on the door frame | orbit | 1 in 3 333 | always | every | space-builders | Braben and Bell, Elite (1984) | a parking accident; station, slot and hulls come from the shared maker |
| `long-name` | A courteous hull | orbit | 1 in 5 000 | always | visible, near | spacecraft | Iain M. Banks, the Culture books (from 1987) | the habit of wry names; every name is new |
| `two-clocks` | Two clocks | system | 1 in 500 | always | radio, visible | compact-objects | Einstein (1915); the flown clocks of 1971; films that sent people there | a measured fact; no wave, no shore, no farewell |
| `three-hearths` **W** | A minute's walk round | small body | one in the universe | always | every | rock-look | Saint-Exupéry, The Little Prince (1943) | a housekeeping, not a person: the flower is ice, there is no glass over it, no figure and no drawing of his |
| `low-stone` S | The stone that keeps missing | small body | 1 in 5 000 000 | 40 s in every 1.91 h | every | ground-history | Newton's cannon on the mountain (printed 1728); Bixby, The Holes Around Mars (1954) | the thought experiment carried out; no cannon, no engraving |
| `slice` S | Cut with a wire | small body | 1 in 5 000 000 | always | visible, near | rock-look | an old saying about the moon; Park, A Grand Day Out (1989) | a picnic left behind; no people, no dog, no rocket, no biscuits |
| `ladder` **W** | Two rungs short | sea | one in the universe | 17 to 20 h | every | rings-ice | Calvino, The Distance of the Moon (1965) | a ladder and a missed chance; no people, no milk, no story |
| `dry-boat` **W** | A long way from water | land | 1 in 10 000 | always | every | buildings | Lucian of Samosata, A True Story (2nd century) | the first ship to the moon; hull from the shared maker, no crew and no war |
| `two-suns` **W** | A bench for two sunsets | land | 1 in 1 667 | 17.6 to 18.2 h | visible, near | buildings | Lucas, Star Wars (1977), and everyone who ever waited for an evening | an empty bench and real optics; no home, no person, no robes, no music |
| `ice-door` **W** | Nobody took it | land | 1 in 3 333 | 6 to 8 h | every | rings-ice | Clarke and Kubrick, 2001 (1968) | the ratio only, and the thing itself is absent: light where the dark slab would be |
| `last-shore` **W** | The last shore | land | 1 in 1 000 | 5.5 to 6.5 h | every | planet-ocean | Wells, The Time Machine (1895) | the hour and a keepsake; no machine, no crabs, no traveller |
| `nines` S | Six by nine | land | one in the universe | always | every | settlements | Adams, The Hitchhiker's Guide to the Galaxy (from 1978) | arithmetic; the famous number is not asked for and not explained |
| `red-stone` S | It is always the red one | land | 1 in 500 | always | visible, near | rock-look | Roddenberry, Star Trek (1966) and its landing parties | three pigments and bad luck; no badge, no uniform, no cut of cloth |
| `uneven-steps` S | Somebody out of step | land | 1 in 500 | 5.5 to 8 h | visible, near | ground-history | Herbert, Dune (1965) | only the walk; what it is meant to deceive is not shown or hinted |
| `ranks` S | Five ranks of eleven | shore | 1 in 333 | 900 s in every 12.4 h | visible, near | small-animals | Nishikado, Space Invaders (1978) | a march rule given to real crabs; no blocks, no shapes from the screen, no sound |
| `pegs` S | The size of a sleeper | shore | 1 in 2 000 | always | visible, near | small-animals | Swift, Gulliver's Travels (1726) | the morning after; nobody large or small is there |
| `fair-race` S | A fair race | land | 1 in 3 333 | always | every | ground-history | Galileo at the leaning tower, as told; the hammer and feather of 1971 | an old question settled quietly; tower, tool and flag are absent |
| `helmet` S | Something came up | hand | 1 in 5 000 | always | every | spacecraft | lone gardeners of film and page: WALL-E (2008), The Martian (2011) | a pot from what was to hand; no boot, no robot, no crop that would tell which |
| `hexes` S | Every cell the same | under ground | one in the universe | always | every | buildings | Borges, The Library of Babel (1941) | a known plan of a building in our stone and light; no text of any kind can be read |
| `long-table` S | Laid for twenty-six | land | 1 in 2 000 | always | every | buildings | Fermi's question at lunch (1950) | the question as furniture; nobody is quoted |
| `two-fell` S | Two things fell | land | 1 in 3 333 | always | visible, near | ground-history | Adams again: an unlucky pair high above a planet (1978) | two holes in the ground; what made them is not shown |
| `eighty-one` S | Eighty-one camps | land | 1 in 5 000 | always | every | ground-history | Le Guin, The Left Hand of Darkness (1969) | a distance and a count of nights; who they were is left open |
| `slow-stones` S | They were further off yesterday | land | 1 in 1 250 | 1 s in every 1 d | visible, near | ground-history | Moffat, Blink (2007); the sailing stones of Racetrack Playa | real geology with one rule added; no statues, no faces |
| `low-wall` S | A wall with one gate | land | 1 in 2 500 | always | every | settlements | Le Guin, The Dispossessed (1974) | a thought about walls; no port, no people, no sentence from the book |
| `fallen-wood` S | All away from one place | land | 1 in 3 333 | always | every | plant-kinds | Tunguska (1908), and a century of guesses in fiction | what an air burst does; no guess is offered |
| `needle-shade` | The last days of June | land | 1 in 3 333 | 11.9 to 12.1 h, few days a year | visible, near | landforms-fire | Verne, Journey to the Centre of the Earth (1864) | shadow and season; no mountain is named, no writing is found |
| `copying-sea` | What the sea gives back | shore | 1 in 2 000 | 11.1 h in every 3.47 d | every | planet-ocean | Lem, Solaris (1961) | a sea that tries; it copies rocks and hulls, never people |
| `warm-ice` | A hard pond | land | one in the universe | always | every | elements | Vonnegut, Cat's Cradle (1963) | a strange state of water in a meadow; no flask, no name, no end of the world |
| `two-pools` | The gatekeeper | shore | 1 in 2 500 | always | visible, thermal | small-animals | Maxwell's demon (1867) | a thought experiment in a rock pool; nobody is named |
| `leaf-twice` | The same leaf | land | 1 in 1 667 | 4 s in every 1.5 h | visible, near | motion | the Wachowskis, The Matrix (1999) | a slip in the clock; no animal, no green, no code |
| `hiss-and-nest` | After the birds had gone | land | 1 in 5 000 | always | radio, visible | buildings | Penzias and Wilson (1964) | an anecdote of science, unnamed; the horn follows its use, not a photograph |
| `lamps-out` | One a minute | land | one in the universe | 21 to 24 h, few days a year | visible, near | cinematic-light | Clarke, The Nine Billion Names of God (1953) | one quiet effect; no faith, no machine and no closing line |
| `bead` **W** | Everything, under a stone | under a stone | one in the universe | always | every | endless-zoom | Blake's grain of sand (about 1803); Men in Black (1997); every book of nested worlds | the picture is our own galaxy at that hour; no marble in a pendant, no cat, no game |
| `five-spots` S | Five spots | under a stone | 1 in 200 | all the time, by steps of 4 d | visible, near | small-green | John Conway's Game of Life (1970) | a rule of arithmetic grown in lichen |
| `sorting` S | The snail that turns stones | hand | 1 in 333 | all the time, by steps of 2.97 h | visible, near | small-animals | Alan Turing's machine (1936); Radó's busy beaver (1962) | a theorem carried out by a snail |
| `square-paths` S | Only right angles | hand | 1 in 333 | 21 to 4 h | visible, ultraviolet | small-animals | Lisberger, Tron (1982), and older games of walls | a habit of snails; no vehicle, no grid, no suit; the first drawing had the blue and orange of the film, now the blue is white |
| `crossing` S | From drop to drop | under a stone | 1 in 500 | 2 h in every 1.04 d | visible, near | spacecraft | Blish, Surface Tension (1952) | the voyage only; the hull is a barrel of our own making and its crew is not seen |
| `all-the-way` S | Eleven, so far | under a stone | 1 in 1 000 | always | every | ground-history | an old joke about what the world stands on; Pratchett (from 1983) | the joke belongs to nobody; plain tortoise-like fossils, no disc, no elephants |

### What each one is, and what the guide says

- **One lamp left on** (`one-lamp`). A single newborn star, lit now, where there is no gas to make it from. *Breaks:* no gas is near; it is simply lit. Guide: "A star has been lit here. There is nothing to make it from."
- **The warm hollow** (`veiled-hollow`). A round hollow whose nearest galaxies all give too much warmth and too little light, as if their stars were being used. Guide: "The galaxies at the rim of this hollow are dim, and warm. The dimmest are nearest the middle."
- **Two ends** (`two-ends`). Two small settlements as far apart as a galaxy allows. The guide lists one of them. Guide: "There is one settlement at the edge of this galaxy."
- **The slow middle** (`slower-inward`). The same beacon stands on many worlds. The nearer the middle, the slower it blinks. *Breaks:* the beat follows the distance from the middle, for no reason in physics. Guide: "All these beacons were made alike. Those further in are slower."
- **Twelve in a row** (`twelve-rulers`). Twelve breathing giants stand in a row at equal steps. The slower each breathes, the brighter it is. *Breaks:* their places are too even. Guide: "Twelve stars in a row. The slow ones are the bright ones."
- **The cloud that stopped** (`leaving-cloud`). A small black cloud comes in, slows down, which clouds do not, sits before a star, and leaves again. *Breaks:* it brakes with nothing to brake against. Guide: "This cloud slowed down when it arrived."
- **Hooded lamps** (`hooded-lamps`). A hundred lit worlds in one cluster. Every lamp has a hood toward the sky, and every radio is silent. Guide: "Every lamp in this cluster has a hood. Nobody will say why."
- **The beats left out** (`missing-beats`). A dead star that ticks, and leaves out a tick each time the count is a prime number. *Breaks:* real ones fall silent too, but not in this order. Guide: "It leaves some beats out: the second, the third, the fifth, the seventh, the eleventh."
- **Seventy-two seconds** (`one-burst`). One strong narrow radio call from an empty field, seventy-two seconds long, once in the life of the universe. Guide: "It was heard once, for seventy-two seconds."
- **An afternoon** (`afternoon-people`). On a dead star, between lunch and dusk, small marks become paths, then squares, then a city, then nothing. Guide: "There was nothing here at noon."
- **The outermost world** (`outer-vault`). Round a star that blew up, one far planet is left. On it a low mast still calls, over a closed door. Guide: "They put it on the planet that would last."
- **Too small to be seen** (`teapot`). A teapot of glazed clay on its own orbit between two planets, too small for any telescope in the guide. Guide: "Nobody can show that it is not there. This is the third planet from which it has not been seen."
- **Five at one table** (`five-worlds`). Five worlds of one size at the corners of an even figure, going round nothing. *Breaks:* such a figure does not last; this one does. Guide: "They go round each other. There is nothing in the middle."
- **The nested system** (`cup-orbits`). Six planets whose steps are those of the five regular solids, one inside the other. *Breaks:* the ratios are exact, by luck or otherwise. Guide: "The five gaps between these six planets are of five sizes, and somebody once thought that all systems were like this."
- **The planet that was worked out** (`empty-orbit`). The chart shows one more planet, close to its star. Go there: nothing. The first planet turns its orbit a little faster than it should, because space is bent. Guide: "Its orbit has been worked out with great care. There is no planet."
- **Lines** (`lines-not-there`). Through a small telescope this desert world is crossed by straight lines. Near by there are none, only rows of dark pits. Guide: "The lines are clearest from very far away."
- **Something of threes** (`threes`). A visitor from between the stars with three pits, three jets and three spins that never quite repeat. Guide: "It has three of everything we can count, and it is leaving."
- **The fifth** (`fifth-berth`). A station stands among the scrap of three before it. The place of a fourth is swept clean: no scrap at all. Guide: "There were four before it. The wrecks of three are here."
- **The last garden** (`far-garden`). A drop of glass, half full of earth, with one tree, one lamp and a watering can. *Breaks:* who mends the lamp is not known. Guide: "The can is full."
- **Twelve in orbit** (`parked-twelve`). Twelve landers circle an ice moon with a sea under it. All were built to land. None did. Guide: "Twelve craft were sent to land here. The ice has no marks on it."
- **Each a year younger** (`cairn-line`). On one rock of a belt stands a small heap that is a machine. On the next rock stands the same, a year younger. Once a year the last one builds another. Guide: "The oldest is worn smooth. The newest is not finished."
- **Back when it was said** (`promised-comet`). A comet comes back every 76 years. On one hill, on the day, there are flowers on a stone much older than the last visit. Guide: "It came back when it was said it would. The one who said so did not live to see it."
- **Paint on the door frame** (`scrape`). A station turns, and so must whoever comes in. The frame of its slot has scrapes in eleven colours, all on one side. Guide: "The slot turns once in two minutes. Not everyone had noticed."
- **A courteous hull** (`long-name`). An old ship whose nameplate holds a whole sentence, mild and slightly offended. Guide: "Its name is I Assumed You Would Knock."
- **Two clocks** (`two-clocks`). Two beacons were set going together, one far out, one deep down. Their counts are now years apart. Guide: "They were started together. One has counted nine hundred years, the other eight hundred."
- **A minute's walk round** (`three-hearths`). A rock one can walk round in a minute, with three knee-high fire hills, one of them out, and one flower, of frost, behind three set stones. *Breaks:* so small a rock cannot be warm inside. Guide: "Two of the hills are swept. The third has been out for a long time, but it has been swept as well."
- **The stone that keeps missing** (`low-stone`). On a small moon somebody threw a stone, level and hard enough. It comes by every two hours at head height, through a gap it has worn in the hill. *Breaks:* only the wearing of the gap is stretched. Guide: "It was thrown sideways. It has not come down yet."
- **Cut with a wire** (`slice`). A drum of pale yellow rock full of round holes. One neat slice is gone. A red cloth lies near it, with an empty plate. Guide: "The rock is a froth of sulphur. The slice was taken before we came."
- **Two rungs short** (`ladder`). Once in a while the moon passes so low over the sea that somebody kept a ladder for it. It is now a little too high. *Breaks:* no moon can hang so low, or be so small and so heavy. Guide: "The ladder used to be long enough."
- **A long way from water** (`dry-boat`). A wooden boat, planked and rigged, sits upright on an airless moon. There is a short furrow behind it. *Breaks:* how it came is not known. Guide: "The furrow behind it is thirteen metres long. It came down gently."
- **A bench for two sunsets** (`two-suns`). Before a salt pan stands one plain bench. On some evenings both suns touch the ground together. Guide: "The seat is worn on one side only."
- **Nobody took it** (`ice-door`). A hole goes through a wall of ice. Its sides stand as one, four and nine. Its corners are sharp to a hair. Nothing is in it. *Breaks:* ice creeps; these edges do not. Guide: "One deep, four wide, nine high. Whatever it was cut round is gone."
- **The last shore** (`last-shore`). An old red sun stands still on the horizon of a sea without waves. On a flat stone lie two white flowers of a kind that does not grow here. Guide: "No plant on this world has petals."
- **Six by nine** (`nines`). Fifty-four stones in nine rows of six. The people who set them had thirteen fingers, and their mark for the number stands on the last stone. Guide: "Six rows by nine. In the counting of its builders, who had thirteen fingers, the sum is written with a four and a two."
- **It is always the red one** (`red-stone`). Five tinted standing stones: two blue, two yellow, one red. The red one has fallen. So it is at every site. *Breaks:* the odds. Guide: "Five stones stood here. The red one has fallen, as it has at every other site."
- **Somebody out of step** (`uneven-steps`). One line of footprints over the dunes: long, short, short, a drag, a wait. No two gaps are alike. Guide: "Whoever crossed here took care not to keep time."
- **Five ranks of eleven** (`ranks`). Fifty-five small crabs in five even ranks go left, take one step to the water, go right, take one step. When some have gone in, the rest walk faster. Guide: "They speed up as their number falls."
- **The size of a sleeper** (`pegs`). A hollow in the sand, the shape of someone asleep. Round it four dozen small pegs, near enough, and threads, all broken. Guide: "The pegs are three centimetres long. There are paths between them."
- **A fair race** (`fair-race`). At the foot of a leaning rock lie a feather and a stone, side by side, each in its own small dent. Guide: "They were let go together, and they arrived together."
- **Something came up** (`helmet`). A helmet lies on its back. Its glass is shut, its lamp is on, and behind the glass there are seedlings. Guide: "The air in it is good."
- **Every cell the same** (`hexes`). Rooms of six sides, above and below and beside each other. Each has twenty shelves. A few lamps are out. *Breaks:* it goes on further than the hill. Guide: "No two slabs have been found alike, and none that can be read."
- **Laid for twenty-six** (`long-table`). A stone table laid for twenty-six. The dust in every plate is equally deep. Guide: "The dust is as deep on every plate. Nobody has been late; nobody has been."
- **Two things fell** (`two-fell`). A long soft hollow as large as a house, and close by a dent as large as a cartwheel, with sherds and purple flowers. Guide: "They fell at the same moment. Only the smaller one seems to have expected it."
- **Eighty-one camps** (`eighty-one`). Two sets of feet and one sledge cross a whole ice sheet. There are eighty-one trodden squares where a tent stood. Now and then the feet change places at the ropes. *Breaks:* snow has kept them too long. Guide: "Two people, one sledge, eighty-one camps. Now and then they changed places at the ropes."
- **They were further off yesterday** (`slow-stones`). Stones on a dry lake have left tracks. All tracks lead toward the place one stands on. They move only while no picture is being taken. *Breaks:* thin ice and wind move such stones; the aim is not explained. Guide: "They have never been seen to move. They were further off yesterday."
- **A wall with one gate** (`low-wall`). A low wall, easy to step over, runs in a ring round an empty field with scorched ground. Inside and outside look alike. Guide: "It encloses the field. From inside, it encloses everything else."
- **All away from one place** (`fallen-wood`). A wood lies flat, each trunk pointing away from one spot. On that spot the trees still stand, bare. There is no hole. Guide: "Nothing was found in the middle except the trees."
- **The last days of June** (`needle-shade`). Three shafts open in a dead crater. For a few noons in the year the shadow of a rock needle points into one of them. Guide: "At noon on a few days the shadow falls on the right-hand one."
- **What the sea gives back** (`copying-sea`). Off each rock of the shore the sea raises a pale copy of it, then lets it sink. Each copy has one thing wrong. If a craft has landed, the next copy is of the craft. Guide: "The copies are good. Each has one mistake, never the same."
- **A hard pond** (`warm-ice`). A pond frozen hard on a hot day. The grass leans over it without touching. Birds go round. *Breaks:* water has no such solid. Guide: "The pond is solid. The day is warm. Nothing here has been drunk from."
- **The gatekeeper** (`two-pools`). Two pools joined by a crack. A tiny crab sits in the crack and opens and shuts its claw. One pool steams; the other has ice on it. *Breaks:* it pays nothing for its knowledge, which is the joke. Guide: "One pool is warm and one is cold. The crab never rests."
- **The same leaf** (`leaf-twice`). At one bend a leaf falls, turns, and touches the ground. Two seconds later the same leaf falls the same way. *Breaks:* it happens twice. Guide: "A leaf fell. A leaf fell."
- **After the birds had gone** (`hiss-and-nest`). A great horn for listening to the sky, with an old nest in it. It hears a faint hiss, the same from every side. Guide: "They took the birds away and cleaned it. The hiss is still there."
- **One a minute** (`lamps-out`). On one night of the year, seen from one hut, the stars go out, one a minute. At dawn they are back. *Breaks:* stars do not. Guide: "The last sheet is filled. The stars seen from here have begun to go out."
- **Everything, under a stone** (`bead`). A glass bead with a galaxy in it. Go closer: it is this galaxy. Go closer still, and there is a field, and a stone. *Breaks:* it holds what holds it. Guide: "It is this one."
- **Five spots** (`five-spots`). Five spots of yellow lichen on squared stone. Four days later they are the same five, one square along and one down. *Breaks:* lichens are slower. Guide: "Every four days they are the same five, one step further on."
- **The snail that turns stones** (`sorting`). A snail goes along a row of pebbles, turning some to their dark side, going back, turning others. After 107 moves it stops for good, with thirteen dark. Guide: "It has four habits and no plan. It will stop after a hundred and seven moves."
- **Only right angles** (`square-paths`). Two snails leave trails that glow, one white, one orange. They turn only at right angles and never cross a trail. One of them has shut itself in. Guide: "Neither will cross a line. The white one has eight centimetres left."
- **From drop to drop** (`crossing`). A wooden vessel shorter than a grain of rice, on four wheels, with lit ports, rolls over dry sand from one drop of water to the next. It is full of water. Guide: "It is watertight, to keep the water in."
- **Eleven, so far** (`all-the-way`). A great fossil shell stands on a smaller one, that on a smaller one. The digging stopped at eleven. Guide: "We stopped digging at eleven. There was one under it."

## 4. Numbers that must be right (COMPUTED, in the tests)

- 9 x 6 = 54, which is written 42 with thirteen fingers.
- The snail's four rules are the four-state machine that leaves the most marks before it stops: 13 marks, 107 moves. The test runs it; the drawing shows the row it leaves.
- The five spots of lichen come back to their own shape one square along and one down after four steps.
- On a small moon of 2 600 m radius and 3 000 kg/m3 a level throw of 2.4 m/s goes round in 1 h 54 min. A person can do it.
- The five ratios of the nested system are those of the inner to the outer ball of cube, tetrahedron, dodecahedron, icosahedron, octahedron, from outside in.
- Two clocks at rest, one far off and one 7.15 radii from a hole that does not turn, count 900 and 800.

## 5. The drawings

`draw/` is Rust and uses the light, mesh, material, world and ground makers of `space-builders` (commit 4f264918, its files are on this branch unchanged) and its developing step from `cinematic-light`. New here: sheets by formula, horns, lumps, small moons, a planked boat, flowers, a forking tree, a snail, a crab, a domed shell, a galaxy marched inside a ball, a thin plume. Eight are 1920 x 1080 at 40 paths a pixel, twenty-four 1600 x 900 at 16 (four of them at 32). All light is traced from suns and lamps, `lift` is 0.

Approximate or unreal in them:
- Stars behind `teapot`, `five-worlds` and `far-garden` are brighter than one exposure would show.
- `last-shore` has a second, small, distant star high behind the camera, so that the near ground is not black.
- The glass of `bead`, `helmet` and `far-garden` reflects but does not bend light; what the bead mirrors is a formula for sky and ground, not traced.
- Neighbouring pixels of like surface were averaged a little against grain.
- `lines-not-there` draws the blurred view with lines of its own; it is not the right-hand picture put out of focus.
- They were judged in visible light. Other bands can be drawn (`band=near`, `band=thermal`) but no sheet of them was made.

**Two strangers** (language models that saw only numbered pictures, no names, no notes) looked at all 32 while most were still small previews.

*One who does not know.* Beauty from 1 to 5, mean 3.3; curious about 28 of 32. Best: the ladder, the ice door, the last shore, the bench, the last garden (5 each), and the boat (5). Worst: the stone that keeps missing, two things fell, five worlds, the wall, the square paths, the five spots. Lasting faults: much blotched brown or grey ground; daylight pictures all lean to khaki; subjects too small or cut off; black shade that eats the thing.

*One who knows.* Named the intended source for 26: 18 with high confidence, 8 with some doubt or beside a second guess. Among them the ladder, the shelves, the footprints, the crabs, the snail, the lichen, the pegs, the feather, the lines, the bead, the pot and the barrel ship. Weak: the wall, the table (guests who never came, but which?), the sledge. Named another: for the ice door *The Door into Summer*, for the stone *The Holes Around Mars*, for the slow stones only the real ones; for the garden, two films at once. **None was called a copy.** Nearest to one: the bead (keep it away from cats and collars), the garden, the three hearths (no glass over the flower, ever), the two glowing trails.

*Then changed:* twelve pictures got a new view or light (stone, two holes, five worlds, wall, trails, shells, feather, snail, sledge, pot, boat, hearths); the blue trail of the film's pair became white; the tent rings became squares; the wall got scorched ground inside; the bead was given calmer glass. The new versions were not judged again.

## 6. What can be remixed

Every record has `vary`: which numbers may change and how far. `relative(record, seed)` gives a cousin inside those limits (tested for all sixty). Parts that can be lent by name to others: bench, table, dry wall, standing stones, ladder, boat, bead with a galaxy, frost flower, glass drop, hooped pot, wheeled barrel, stone furrows, tent places, uneven prints.

One-offs: `nines` (one other number and the joke is gone), `cup-orbits`, `one-burst`, `two-fell`, `warm-ice`. Shown for one: `pots` has the first pot, eight cousins from seeds 1 to 8, and one half way between the first and the fifth. **Not done:** the same for the other fifty-nine; the scenes' cameras and some measures are typed into the Rust, not yet read from the records.

## 7. What must still be joined

- Real facts for `needs`. The names here (`air`, `T`, `sea`, `airless`, `ice`, `sand`, `people` ...) are near those of the world atlas but were not joined to it.
- Addresses: any text works; the catalogue numbers of `names-and-search` are meant. What lies inside galaxies there is still a stand-in, so homes of the one-of-a-kind were not listed: they would change.
- `spot` needs the ground of the world as a question: is this place good?
- Each maker must take up its own nods; the engine shows none today.
- The bead should open on the galaxy one is in; that is for `endless-zoom`.

## 8. All the ideas

150 were collected: the sixty above and these ninety.

**Too close to the thing itself: dropped as doubtful.**

- A drowned statue on a beach that turns out to be home: the image belongs to the film.
- Rings of ink that say a whole sentence at once: the drawn signs are the work's own.
- A small folded paper animal on a doorstep: it is the film's own clue.
- A spinning top that will not fall: a prop, known at sight.
- Five notes answered by a hill with lights: a tune.
- A flat-topped hill, copied in clay in every house: leads straight to one film.
- A seedling in an old boot: a prop; became the helmet.
- A robot in moss that tends a garden in the sky: a figure.
- A blue box larger inside than out: the box; the idea alone is below.
- A ring of stone that opens on another place: the device itself.
- A cube with a heart, kept too long: a prop.
- A round moon that is no moon: a line and a machine.
- Broken spectacles on the steps of a full library: a prop in a famous last shot.
- A sentence scratched in ice telling landers to keep off: a line; became the twelve craft.
- Footprints of someone invisible, with claws: a creature.
- A tall thin walker on three legs, rusted, in a canal: a machine.
- A red weed that chokes a valley and dies of a cold: good, but it asks for a species with a known name.
- A face in the rock: a real picture with a cult round it.
- A gold disc with a map of pulsars: a real drawing.
- A bone that was thrown up and came down as something else: a cut from one film.

**Good, but another nod does it better.**

- A pyramid one can see only by the stars it hides: the ice door has more light in it.
- A boulder hollow inside, the hollow larger than the boulder: the bead is the same surprise, smaller.
- A hatch in a wood that clicks every 108 minutes: a number without a joke.
- A world without a sun, seven small ones in its place: the five worlds.
- A swarm round a star with one gap that points somewhere: the warm hollow.
- A beam that sweeps an empty part of the sky: the beats left out.
- A field of 1 679 tiles, light and dark: the beats left out.
- A second station that is a copy of the first, unlit: the fifth berth.
- A ship's log that ends in the middle of a: wants reading.
- A table laid the day after the invitation was sent: the long table.
- A row of eight stones and a small ninth, moved a little off: the red stone.
- Two golf balls on an airless plain: the feather and the stone.
- A moth pressed in a machine, with a date: the horn and its nest.
- A foil and stick balloon in a field, guarded: a joke that needs its caption.
- A wooden top hat of a crater with a wire fence round it: the same.
- A dog's tracks out of a burnt station: a horror, and out of key.
- Two sets of tracks from one boot, side by side, talking: the two sledgers.
- A cat's fresh prints in a dead ship: the watering can says it more gently.
- A greenhouse where the taps still run at six: the last garden.
- A house alone on a plain whose lamps go on each evening: the last garden.
- A cradle of stone, rocked by wind: needs a saying to be known.
- A tree that only the shade of a comet feeds: the last garden.
- A shaft in a hill that points where the moon will be in four days: the needle's shadow.
- A bird that carries a lamp to lead ships astray: no joke in it.
- A machine as deep as a sea, still humming: the six-sided rooms.

**Good, and kept for later.**

- Three rock pools that hold one tide, a day apart: for the makers of shores.
- A plateau at 233 C where leaves of mica lie in stacks: a dry joke for lava lands.
- Black grains that rise at dusk, take a shape and fall: wants other-life's dust.
- A meadow with flattened circles and a line of ribbons through it: wants motion's grass.
- A herd with one animal that has no warmth and never eats: for the infrared; wants a finished herd.
- Beneath a poisoned wood a hall of clean sand and sweet air: for studio-worlds.
- A grey harbour whose sky is flat in every band: weather.
- A people whose doorsteps are fenced like cliffs, at 40 g: settlements.
- A street of houses with a gap in which eight rooms once were: buildings.
- A heap of small round furry mosses in a grain store, doubling: small-green.
- An ant hill with eleven chimneys, smoking: small-animals.
- A flower with a throat as long as an arm; its moth is found years later: plant-kinds.
- Two coasts that fit, with one broken wall on both: settlements.
- A deep well lit to its floor on one noon, and a pole elsewhere with a short shadow: settlements.
- A tortoise-like grazer with a pond on its back and ducks in it: creatures.
- A loom whose cards are leaves: settlements.
- Palms that lean aside once a week, for nothing: motion.
- A town where every lamp fails for half an hour once a year: settlements.
- A plank bridge over nothing, worn in the middle: buildings.
- A signal filed as a greeting that is, read again, a warning: the ear band.
- A world where night comes once in two thousand years, and piles of firewood: sky and settlements.
- A globe of water held up by nothing with one fish: other-life.
- Small bottles of dew that rise at dawn, on a belt: elements.
- A creature that all dogs look up for, one night a year: needs animals that look up; with respect.
- A door that opens a little before one comes: motion.
- A lighthouse at the edge of a galaxy: space-builders.
- A garden of hedges that is the same from every entrance: settlements.
- A geyser and its neighbour that throw one pebble to and fro: landforms-fire.
- A fire on a small moon that is always twenty-two minutes old: cinematic-light.
- A moss that spells the sum of itself: small-green.
- A hill that is a sleeping animal at four o'clock only: terrain-shared.
- A cooling tower of birds that turns, always clockwise, at the hour: birds.
- A robot buried to the neck by dust, one lamp alive, facing the sun: spacecraft; with respect.
- A frozen wave with a boat in it, both upright: ocean.
- A room with nineteen doors in a row and a candle, burnt down: buildings.
- A rock with a handle: rock-look.
- A planet with a seam: planet-geology.
- A map of the place one stands on, with a mark that moves: buildings.
- A cloud that keeps its shape for three hundred years: planet-clouds.
- A bench at the edge of a black hole's shadow: space-builders.
- A bell that rings before it is struck: sound.
- A tower that stands on its lightning: weather.
- A lake that reflects yesterday's sky: the shared light; breaks a law, lovely.
- A chain of islands spelling a proof: terrain.
- A star with exactly one spot, always facing us: stars-close.
