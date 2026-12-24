# Architecture: the many ways people build

A way of building is a record: numbers and named parts that hold for all the houses of a people in a place and time. One maker turns any record, a use, a purse and a seed into a building through the shared builder of `cloud/buildings`. No way has code of its own, so any two can be mixed, a roof can be lent, a way can move to another climate or drift for centuries, and the maker can find ways nobody named.

All of it stands under `people`, off by default; nothing here is wired into the engine. The pictures are offline drawings by the path tracer of `living-ground`; the engine did not draw them. They lie on `cloud/architecture-images`.

## 1. What rests on what: read this first

**No source was opened.** The network rules of the cloud session let searches through and refused every page (some two dozen hosts were tried: UNESCO, Historic England, the Met, Archnet, Getty, university and code pages). So the job's '40 sources or more' is met only in a weak sense: 115 sources were *found by search* and read as search excerpts. The notes tag each fact as excerpt or as memory (PRIOR). Most dimensions, nearly all words in other languages and most of the history are PRIOR. Treat every number in the records as a sound starting value, not as a survey. The next job with an open network should check, first of all: storey heights and wall thicknesses, the words, and the sizes under 'still to verify' in each note.

| Note | Covers | Found, not opened |
|---|---|---|
| `architecture-notes/west.md` | Africa, West Asia, Mediterranean: 17 ways | 27 |
| `architecture-notes/east.md` | Asia and the Pacific: 19 ways | 23 |
| `architecture-notes/europe-americas.md` | Europe, the Americas: 21 ways | 26 |
| `architecture-notes/future-craft.md` | modern and future building, ornament as craft, shape grammars, streets | 39 |

Each note gives for every way: cause; what one sees from afar, at ten metres and at one; numbers; rich and poor; change; what was borrowed; own words; what to be careful with.

What the reading changed in the maker:
- **The longest beam to be had sets the room.** About 3 m of mangrove, palm or juniper gives the narrow rooms of the Swahili coast, Yemen and the Aegean alike. `plan.d` and `plan.bay` carry it.
- **Law draws fronts.** Covered walks, a cornice height, recessed sashes and narrow frontages are rules in the record, not ornament.
- **Neighbours differ by cause** (age, purse, owner, builder), and share lines. Random noise on each house looks false; see section 5.
- **Ornament grows from the unit and the joint.** Bricks step by half a brick and a course; a weave can only go over or under; a casting repeats exactly.

## 2. The record

`photoreal/tools/objects/architecture/way.ts` holds the type, the plain way every record starts from, and what can be done with records. `records/` holds one JSON file for each way, only with what differs from the plain one, and `index.json`. Version 1.

| Part | Holds |
|---|---|
| `plan` | kind (house, court, round, compound, ring, stack, tent, bent, boat, pod, glass), width for poor and rich, depth of a range, storeys, ground storey and growth upward, height of the floor and what lifts it (plinth, posts, podium, water, legs), gable or eaves to the street, symmetry, window bay, party walls, jetty |
| `wall` | matter, coat, thickness, inward lean, corner stones, another wall above, foot, timber frame, lines at the floors, stripes |
| `roof` | form, pitch, cover and matter, eaves, verge, parapet, shape (hollow, bellied, kneed, vaulted, saddled, turned up or down at the corners, small gable over a hip), gable walls, roofs over roofs, dormers, chimneys |
| `open` | head, size, share of bays, filling, frame, set-back, growth with height, hood, shutters, windows from end to end, door |
| `front` | gallery, portal, stoop; posts with head, foot, taper and flutes; rail; arches; balconies or hanging boxes |
| `ornament` | list of: where it may sit, craft, motif, size of a cell, matters, from which purse up |
| `crown` | dome, tower, and what stands on homes (wind towers, kiosks, tanks, panels, plants) |
| `colour` | walls, wood, accent, and how alike neighbours are |
| `poor`, `rich` | what changes toward either end; numbers slide, choices switch |
| `near`, `words`, `cause`, `glance`, `care` | neighbours it learns from; own words; why; how it is known; what to respect |

**Ornament has a grammar** (`buildings/craft.ts`). A motif is a rule on a cell: star, step, key, scroll, leaf, diamond, lattice, chevron, disc, cusp, twill, tooth, each with a few numbers. Stars are drawn by polygons in contact: from the middle of each side two lines leave at one angle until they meet their neighbours. The hand that works a motif is one of eight: carved, laid in brick, cut in tile, woven, cast, painted, pierced, moulded. The same motif comes out differently from each: laid figures are set brick by brick while the wall is laid, tiles differ in tone, castings do not, a pierced one keeps only its bars.

## 3. What was added to the shared builder

Nothing was forked. New files in `photoreal/tools/objects/buildings/`: `sweep.ts` (roof shapes), `craft.ts` (ornament), `front.ts` (posts, bracket sets, free walls, gables, domes, spires, galleries, balconies, hoods, awnings, steps, cloth in tension, vaults of bent bundles), `figure.ts` (a person to measure by). Changed there:
- `roof.ts`: covers as one shared function; barrel tiles, standing seam, waved sheet, shaggy straw, glass in bars, solar panes, plain coats; slabs without pole ends.
- `matter.ts`: about thirty more matters; `dyed` keeps a matter's pieces and changes its colour; brick and boards lost their lichen, which had shown as pale flakes at any setting.
- `solid.ts`: a figure can be worked in while a face is laid; mortar no longer shows through flat bricks; coats run true at corners and openings; upright boards are cut to a gable and do not fan out; a ring of stones no longer makes a broken wedge at a pointed crown.
- `house.ts`: parapets follow leaning walls. `stand.ts`: loads of the new covers, cast frames, glued timber and iron.

## 4. The ways

77 records: 64 of what people have built and 13 of the next centuries (ours, from published practice and limits; labelled OURS in the record).

| Record | What it is | Where | When | Good as a base for |
|---|---|---|---|---|
| `hide-shelter` | Hide and bough shelter | northern plains, ice age | 18000 BC to 9000 BC | any small frame under a skin; the first houses |
| `roof-town` | Town entered by its roofs | Anatolia, new stone age | 7100 BC to 6000 BC | cells wall to wall, streets on top |
| `reed-hall` | Reed hall of the marshes | southern Mesopotamia | 3000 BC to 2000 | bent bundles as arches, no wood at all |
| `mud-river` | River village of mud brick | the Nile | 2600 BC to 1900 | battered mud walls, flat roof, coved top |
| `brick-plain` | Brick of the great plain | Mesopotamia | 2500 BC to 500 BC | recess and buttress, stepped platforms |
| `post-lintel` | Colonnaded hill town | Greek world | 550 BC to 100 BC | post and beam in stone, low tiled gable |
| `arcade-town` | Brick and arch city | Roman Mediterranean | 80 to 350 | arches in rows, flats over shops |
| `layer-stone` | Layered stone and beam | highlands of the Horn of Africa | 100 to 1300 | stone in bands tied by timber, stepped faces |
| `stair-lime` | Lime plaster on stepped platforms | Yucatan and the Peten | 300 to 900 | broad steps, long low rooms, pierced crest |
| `cedar-plank` | Great plank houses | North-West Coast of America | 500 to 1890 | broad low gable of split cedar |
| `black-tent` | Goat-hair tent | deserts from the Sahara to the Gulf | 900 to 1950 | cloth in tension, open to the lee |
| `post-hall` | Post and bracket halls | China and lands around | 900 to 1850 | floating roof on red posts |
| `striped-dome` | Striped walls and small domes | eastern Rome and the Balkans | 900 to 1450 | brick and stone in bands, dome on a drum |
| `round-thatch` | Round house under a cone of grass | eastern and southern Africa | 1000 to 1950 | drum and cone, many small houses for one home |
| `snow-vault` | Snow house | the central Arctic | 1000 to 1960 | a spiral of cut snow |
| `white-tower-town` | Tower houses of the highland | southern Arabia | 1000 to 1960 | one family stacked high, white lace on brown |
| `gate-tower-south` | Granite and lime temple towns | southern India | 1100 to 1900 | steep painted gate towers over low tiled streets |
| `pueblo-step` | Stepped earth town | the dry south-west of North America | 1100 to 1900 | rooms on rooms, ladders, round beams |
| `sod-stave` | Turf roofs and staves | Norway and the north Atlantic | 1100 to 1850 | upright planks or logs under grass |
| `pointed-stone` | Pointed stone town | north-west Europe | 1180 to 1500 | ribs, buttresses, steep roofs |
| `catcher-court` | Desert town of courts and wind towers | the Iranian plateau | 1200 to 1930 | court, deep arch, tower that drinks wind |
| `felt-ring` | Felt tent of the steppe | inner Asia | 1200 to 2000 | round, light, packs on animals |
| `open-oval` | Open houses of the islands | Samoa and central Polynesia | 1200 to 1960 | posts, great thatch, no walls |
| `coral-lane` | Coral town of the monsoon coast | the Swahili coast | 1300 to 1930 | white rag walls, carved doors, palm on the roof |
| `high-arcade` | Medina of white walls and hidden courts | the Maghrib | 1300 to 1950 | blank outside, tiled arcade inside |
| `toron-earth` | Earth town of the inland delta | western Sahel | 1300 to 1950 | pilasters, pinnacles, beams left standing out |
| `fitted-stone` | Fitted stone and thatch | the central Andes | 1400 to 1540 | leaning walls, trapezoid openings, no mortar |
| `white-highland` | White houses of the high plateau | Tibetan plateau | 1400 to 1980 | leaning walls, black-framed windows |
| `ranked-palace` | City palace of ranked floors | Italian towns | 1440 to 1650 | heavy foot, fine top, huge cornice |
| `fach-frame` | Tall frame houses with braces | German and Alsatian towns | 1450 to 1750 | framed gables, figures in the bracing |
| `wet-green` | Wet green village | lowland England | 1450 to 1750 | the English village house: frame, thatch, tile, hearth at the end |
| `brick-valley` | Brick towns with carved windows | Kathmandu valley | 1500 to 1930 | red brick, dark lattice, struts under wide eaves |
| `earth-ring` | Ring houses of rammed earth | the hills of Fujian | 1500 to 1960 | a clan in one wall |
| `grey-court` | Grey brick courts of the north | north China | 1500 to 1949 | walls to the street, rooms to a court |
| `painted-earth` | Painted earth homesteads | savanna south of the Sahel | 1500 to 2020 | low rounds and boxes round a yard, geometry in three earths |
| `stilt-river` | Houses on posts by the river | mainland South-East Asia | 1500 to 1960 | steep roof, floor above the flood |
| `white-cubes` | White island village | Aegean islands | 1500 to 2000 | lime over everything, stairs outside, vaults |
| `white-horse` | White walls with stepped fire gables | south Anhui | 1500 to 1900 | white planes ruled with black tile |
| `bent-cornice` | Bowed eaves of the delta | Bengal | 1550 to 1900 | any roof that droops at the corners like bent bamboo |
| `red-court` | Red sandstone courts and kiosks | Mughal north India | 1560 to 1750 | dome, cusped arch, slab eaves |
| `alpine-loft` | Wide-roofed farmhouses of the Alps | the Alps | 1600 to 1920 | stone below, timber above, one great roof |
| `long-room` | Timber upper floors over stone | Balkans and Anatolia | 1600 to 1920 | light bays stepping out over a blind foot |
| `rain-court` | Low roofs round a rain court | Kerala | 1600 to 1950 | deep tile eaves, timber gables with slats |
| `ship-ridge` | Saddle-roofed great houses | upland Sulawesi and Sumatra | 1600 to 1960 | ridge rising like a hull, gables leaning out |
| `step-gable` | Canal houses with worked gables | the Low Countries | 1600 to 1760 | narrow plot, big windows, hoist at the top |
| `warm-floor` | Warm floor, open hall | Korea | 1600 to 1950 | soft curved roof over white panels |
| `paper-bay` | Post grid, paper and lattice | Japanese towns | 1650 to 1930 | dark low fronts of slats, measured by the mat |
| `carved-front` | Carved fronts with hanging bays | western India | 1700 to 1930 | stone cut like wood, screens for shade and eyes |
| `log-fret` | Log houses with lace round the windows | northern Russia | 1700 to 1930 | stacked logs, sawn trim |
| `steep-farm` | Great thatched farm roofs | mountain villages of Japan | 1700 to 1950 | a roof with a house under it |
| `tile-street` | Tiled fronts by the Atlantic | Portugal and Brazil | 1750 to 1930 | glazed squares over the whole wall |
| `brick-terrace` | Brick terrace of the building acts | British towns | 1760 to 1880 | one house repeated by lease and law |
| `clapboard` | Boarded frame houses | New England and the Middle West | 1780 to 1920 | sawn boards, light frame, porch |
| `brick-mill` | Brick works and mills | northern England and its copies | 1800 to 1910 | one bay repeated until the power runs out |
| `five-foot` | Shophouses with a covered walk | ports of the Straits | 1840 to 1940 | one narrow front repeated, shade by law |
| `house-boat` | Boats to live in | lakes and rivers of southern Asia | 1850 to 2000 | a house on a hull |
| `iron-front` | Iron and glass city | cities of the railway age | 1850 to 1910 | thin cast posts, wide glass, one mould used again |
| `mansard-stone` | Stone apartments under zinc | Paris and cities after it | 1853 to 1914 | one cornice for a whole street |
| `veranda-tin` | High-set houses with verandas | Queensland and the Caribbean | 1870 to 1935 | timber on stumps under a tin hip |
| `glazed-ribbon` | White walls and long windows | Europe between the wars | 1920 to 1939 | smooth prism, ribbon window, flat roof |
| `board-concrete` | Frames of bare concrete | worldwide after the war | 1950 to 1978 | deep grid, board marks, weather streaks |
| `glass-slab` | Towers behind a glass skin | business cities | 1955 to 2020 | steel frame, thin mullions, sky for a face |
| `self-built` | Self-built hill quarters | cities of Latin America | 1960 to 2025 | red block and grey frame, always one floor to come |
| `crowd-block` | High homes with patched fronts | east Asian ports | 1965 to 2020 | one plan, a thousand additions |
| `ice-legs` | Stations on legs | polar plateau, 2020 to 2120 | 2020 to 2120 | rounded pods above drifting snow |
| `nest-hall` | Halls of woven cane | the wet tropics, 2030 to 2150 | 2030 to 2150 | bent bamboo ribs, basket walls |
| `earth-print` | Printed earth houses | dry lands, 2040 to 2120 | 2040 to 2120 | layers, no corners, thick hollow walls |
| `float-quarter` | Floating streets | deltas, 2040 to 2200 | 2040 to 2200 | houses on concrete boxes, tied to posts |
| `green-storeys` | Planted storeys | the wet tropics, 2040 to 2150 | 2040 to 2150 | shade grown on the outside, open floors |
| `patch-work` | Built from what was there | old cities, 2040 to 2140 | 2040 to 2140 | found parts, honest joints, no two windows alike |
| `timber-tall` | Tall timber town | cool cities, 2040 to 2100 | 2040 to 2100 | glued frame shown behind glass, loggias |
| `cut-stone` | Sawn stone frames | limestone regions, 2050 to 2150 | 2050 to 2150 | whole blocks as posts and beams, quarry marks left |
| `dust-vault` | Vaults under dust | the Moon, 2060 to 2200 | 2060 to 2200 | pressure hull inside, sintered blocks outside |
| `great-tent` | Quarters under one skin | cold or stormy places, 2060 to 2250 | 2060 to 2250 | a street roofed with cloth of air |
| `heat-shade` | Towns under shade | lands of 50 degrees, 2060 to 2200 | 2060 to 2200 | thick earth, cloth over the lane, towers for night air |
| `dyke-town` | Houses in the sea wall | low coasts, 2080 to 2300 | 2080 to 2300 | a hill that is also a street |
| `grown-frame` | Houses grown into trees | mild wet lands, 2100 to 2300 | 2100 to 2300 | live trunks as posts, floors hung between |

## 5. Streets

`street.ts`: a street is a record too: seed, width, paving, walk, water, bend, slope, a row for each side (which ways, which uses, purses, years since the last mending, gaps, set-back), signs of use, trees, what closes the view, hills, eye, light. `own()` in `build.ts` lets each builder do things a little otherwise: heights, bays, window sizes, pitch, the clay of the year, the shape of the gable where several are in use. How much depends on `colour.alike`, so terraces and castings stay regular and villages do not.

`figures.ts` `yearStreet(year)` runs one northern street from 1200 to 2300. Each plot keeps its width; a house stands until its time is up (two to four hundred years, by seed) and the next is built in the way of that year; the church stays. No picture is staged: the year is the only input.

## 6. A space, not a list

Four proofs are drawn on one sheet (`space.png`), all from `space()` in `figures.ts`:
- **Two mixed.** A wet green village house and a grey court house at 0, 30, 50, 70 and 100 in a hundred. Numbers slide (pitch, floors, height), named parts change sides one after another. At 70 a one-storey framed house with lattice windows and a clay tile roof stands there, which neither parent has.
- **A roof lent.** One boarded house with its own roof, then with those of four others. The saddle roof is far too big for the house below: a lent roof keeps its own height rule, and nothing tells it to be modest.
- **Four hundred years.** The wet green house, neighbours by its record. The first two centuries change little (doors, window sizes); the third brings a slate roof and coped gables, the fourth a further floor.
- **Another climate.** A white earth house of dry hills moved to rain, a cold coast, deep snow and long frost. The flat roof is pitched, the wall turns to boards or logs where clay is scarce, a hearth comes, the tiled door stays. The tile frame keeps the height of the old arched door and stands a little too tall round the new one.

Ten nobody named, from `invent(1)` to `invent(10)`; same number, same way:

| No | Land | Learnt from | Idea of its own | Nearest known way (unlikeness) |
|---|---|---|---|---|
| 1 | northern plain | grey-court, post-hall, iron-front | gables in a soft wave | grey-court (3.7) |
| 2 | tropic | stilt-river, coral-lane, rain-court | gables in a soft wave | gate-tower-south (4.1) |
| 3 | plateau | step-gable, cedar-plank, alpine-loft | a hanging box of screens | step-gable (2.8) |
| 4 | islands | high-arcade, post-lintel, wet-green | an open gallery on every floor | mud-river (3.1) |
| 5 | plateau | pueblo-step, brick-terrace, clapboard | pinnacles that keep the coping down | coral-lane (3.9) |
| 6 | savanna | toron-earth, veranda-tin, bent-cornice | ridges that climb at their ends | stilt-river (5.0) |
| 7 | dry hills | layer-stone, carved-front, mansard-stone | two roofs, the upper a vent | layer-stone (3.0) |
| 8 | coast | mansard-stone, tile-street, layer-stone | walls that lean in | mansard-stone (2.4) |
| 9 | northern plain | warm-floor, iron-front, long-room | a hanging box of screens | striped-dome (3.6) |
| 10 | snow | brick-plain, steep-farm | ridges that climb at their ends | brick-plain (4.2) |

Unlikeness counts parts that differ; two known ways picked at random are usually 4.5 to 7.9 apart (middle 6.3), and anything under 1.9 is thrown away. A known way lies 3.1 from its own nearest neighbour (middle of 77), the ten 3.7, so they are as distinct as the known ones are from each other. The idea does not always show: number 4 should have galleries, and the street view shows none.

## 7. What can be remixed

- **Records:** all in `records/index.json`, each with a line on what it is a good base for. Any number may slide; `fit()` brings back what cannot stand, shed water or be had, and says what it changed.
- **Parts lent by name:** plan, wall, roof, open, front, ornament, crown, colour (`lend(a, 'roof', b)`).
- **Mixes:** `mixWays(a, b, t, seed)`. Numbers slide; named choices fall to one side by seed. Known weak spot: tents, boats, pods, vaults and ring houses pass on their walls, colours and ornament but not their plan's own shape when mixed with a house.
- **Moves:** `moveTo(way, climate, stores)` changes what weather and stores force and keeps habits.
- **Time:** `drift(way, years, seed, neighbours)`, one step for each hundred years.
- **Unnamed:** `invent(n)`: a land, what it yields, two or three teachers, one bold idea of ten, colours from its own ground, a figure in the hand of its builders. It throws away what does not stand and what is too like a known way.
- **Ways for others:** the makers take any body size only through the shared builder; doors here are for people.
- **One-offs left:** the light and camera of each street in `views.ts` are set by hand; `placeOf()` sets them by rule for any way.

## 8. Respect

Crests, carved ancestors, temple figures, scripture and glyphs are not made, and each record says so under `care`. Where such things belong, the maker leaves a plain field or plain geometry. Records have descriptive names; no named building was copied.

## 9. Cost and the engine

Not wired into the engine, so there is no frame time. Measured in Node on four busy cores, one home of each of the 77 ways:

| Seen from | Time, median / worst | Triangles, median / worst |
|---|---|---|
| 10 m | 0.8 s / 8.6 s | 130,000 / 1,120,000 |
| 50 m | 0.6 s / 4.4 s | 73,000 / 512,000 |
| 200 m | 0.4 s / 5.0 s | 35,000 / 264,000 |

The time was taken while other pictures were being drawn; on an idle machine it is lower. A street is 0.4 to 2.4 million triangles and 4 to 19 s to build. All records together are about 330 kB on disk.

**The far form is too heavy.** 35,000 triangles for a house at 200 m is some twenty times what a town needs. The next step is a far form for each way: walls as flat sheets, openings painted, roof as slopes. The records already say all that such a form needs.

To put it in the engine: port `way.ts` (plain numbers), `design.ts` and `craft.ts`; the matters and `solid.ts` belong to the shared builder. Seeds go through one small generator (`Rand`), and nothing reads the clock but the year handed in.

## 10. Judging

Each round a fresh judge (a language model that sees only numbered copies in shuffled order, no names, no words on the picture) says which part of the world and which age, and names the worst faults. The causes were then mended in the makers, not in single pictures. The judges are models, not people who live in these places; that is the weakest point of this count.

| Round | Shown | Part of the world right | Age right | What it led to |
|---|---|---|---|---|
| 1, 2 | streets | looked at by the maker only | | floating floors, mortar blotches, slits at corners |
| 3 | 14 streets | 12 of 14 | 12 of 14 | builders differ (`own()`), closed vistas, boats, bridges |
| 4 | streets | looked at by the maker only | | gutters, doors, log corners |
| 5 | one home of all 77 | 61 of 77 | 64 of 77 | great halls, straw, roof towns, frames |
| 6 | 14 streets | 12 of 14 | 14 of 14 | parapets, wires, ground |
| 7 | 8 close details | 6 of 8 | not asked | tile joints, plates under brackets; craft 4.1 of 10 |
| 7 | 10 unnamed | not asked | not asked | believable 6.3, own idea in 9 of 10 |
| 8 | one street, nine years | | 9 of 9 in the right order | no kerbs before 1700, lamps of their time |
| 9 | 10 unnamed again | not asked | not asked | believable 6.2, own idea in 6 of 10; boards had covered windows |
| 10 | 14 streets | 12 of 14 | 14 of 14 | lean-to roofs without posts, sticks and pinnacles of the delta; believable 6.1 |
| 11 | one plan, twelve ways | 11 of 12 | 10 of 12 | rafters through tiles, studs behind daub, decks through leaning walls; believable 6.8 |
| 12 | the 14 streets as delivered | 13 of 14 | 14 of 14 | quality 6.3 of 10; the worst, the fire gables beside an empty field, was planted afterwards and not judged again |

Of the 77 homes, the past did better (53 of 64) than the future (8 of 13): judges read printed earth as old earth, and timber towers as today. A future way can only be told where it stands next to an older one.

**What still gives it away**, by what judges named most:
1. One hand built it all. Windows, balconies and boxes repeat without repairs, additions or mistakes.
2. Parts meet but are not joined: stairs that stop beside a door, balconies before a window with no door, awnings and washing with no fixing.
3. Empty: no people, animals, tracks or litter.
4. The ground is plain, and joins the wall in a line.
5. Close up, carving and tile are too shallow and too clean (4 of 10).
6. Blotches in deep shade are the denoiser of the offline drawing, not the maker.

## 11. How to run

```
cd photoreal/tools/objects/living-ground/draw && cargo build --release
cd ../../architecture
node run.ts OUT village,canal 1920 32          # streets of views.ts
node figures.ts OUT twelve|time|unnamed|close 960 16
node figures.ts OUT look:grey-court,five-foot 640 12   # single homes; a use as last word
node figures.ts OUT uses:toron-earth 640 12    # fifteen uses of one way
node figures.ts OUT place:all 640 8            # a street for every way, set by rule
node sheet.ts OUT/homes && ./shoot.sh OUT/homes zone=0.8
node invent.ts 10                              # who taught them, which idea, what was thrown away
node check.ts 0/4                              # every use of every fourth way: broken shapes, what does not stand
node --test tests/*.test.ts ../buildings/tests/*.test.ts
```
