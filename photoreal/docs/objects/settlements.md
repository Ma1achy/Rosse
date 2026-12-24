# Settlements: people on the land

Work of `cloud/settlements`, started 24 December 2026. Code: `photoreal/tools/objects/settlements/`. Pictures: branch `cloud/settlements-images`.

A settlement here is a process on the solved land: sites are weighed, ways are worn, land is shared out, towns grow plot by plot. There is no city template and no list of styles by country. Off by default (`people`): nothing in this folder is read unless a world is asked to be lived in, and it writes no file that others read.

**How sure the numbers are.** SEARCH: seen in a search summary of the source. PRIOR: typed from memory. OURS: chosen by us, no source. DERIVED: arithmetic. COUNTED: by our program. **No paper was read in full:** the network here refused the paper sites, so nothing is marked READ. The methods were taken from abstracts and summaries, and all code is our own.

## 1. In short

- One region of 23 km of the made world `terra` is grown from the year 700 to 2020 and can be looked at in any year. The same code, with other numbers for the people, makes a rice-growing hill country and a dry land with watered gardens.
- Old lines stay. A furlong ploughed in 1100 is a hedged close in 1750, a block of terraces in 1890 and a tower plot in 2015, with the same outline.
- Everything carries its year, so a clip of a thousand years is the same record read at other dates.
- The builder of `cloud/buildings` puts real houses on our plots near the eye; plain blocks stand in beyond.

## 2. What it is made of

| File | Holds |
|---|---|
| `people.ts`, `records/` | the record of a people, version 1; five records; checks; mixing two records |
| `plot.ts`, `plots.ts`, `example.ts` | the interface to buildings; writes a settlement's plots and works |
| `builder.ts` | from our plot to the plot of `../buildings`, footings on slopes |
| `land.ts` | the solved land as settlers meet it: streams, flood height, soil, slope, fetch, stone to hand |
| `places.ts` | weighing of sites |
| `ways.ts` | cheapest lines, wear, grades, curves, bridges, tunnels, locks |
| `fields.ts` | parishes, furlongs, strips, closes, steps, watered gardens, what grows |
| `history.ts`, `towns.ts` | who comes when; growth by plots, fields, renewal |
| `coast.ts` | quays, won land, breakwaters, channel, buoys, lights, berths |
| `stage.ts`, `mass.ts`, `boats.ts` | the land and what stands on it as a scene |
| `plan.ts`, `five.ts`, `why.ts` | plans; printed reasons (`reasons-*.txt`) |
| `views.ts`, `shoot.ts`, `clip.ts`, `clip.py`, `keep.ts` | pictures, clips, regions kept on disk |

### Steps

1. **Sites.** Each cell of 30 m is weighed by fresh water within some 120 to 700 m, height over the flood, soil within 700 m, level ground, shelter from the main wind, a crossing with firm banks, quiet deep water, and high ground where war is likely. The best site takes land by cost of walking until about 300 ha of full worth is found, then the next one chooses. Spacing comes out of this: 1.77 km on average, from 0.93 to 2.99 (COUNTED).
2. **Ways.** Cheapest line over 30 m cells with sixteen bearings. Cost grows with the square of grade over what the vehicle likes; water has a toll by width; wet ground and slopes cost more; a way already there costs 0.4 of new ground, so paths gather. Rails, canals and motorways see the ground with bumps taken off, pay for the earth, go through a hill when that is cheaper than round it, and are opened out until bends are wide enough.
3. **Levels.** The height of a way is half way between the highest line that stays under the ground's reach and the lowest over it, both within the grade. So the grade holds everywhere and cut nearly equals fill.
4. **Land.** Ways, streams, shores and parish bounds are cut into faces; faces are split until each piece suits one use (plough, meadow by the water, wood on steep or far ground, hill), then into furlongs, then into closes with a hedging year for each parish. Cuts follow the slope. Old ones bend as an ox team turned; those after 1700 are drawn with a ruler.
5. **Towns before steam.** Homes fill the sides of ways from the middle out; when these are full a lane is worn across to another way. Church, green or market come first and later plans go round them.
6. **Towns after.** The piece of land worth most is laid out whole: its bounds become ways, streets run along its long side, plots stand back to back. What is built follows the year and the price: tall town houses, terraces, villas to windward, sheds by rail and canal, semis, slabs, courts, towers.
7. **Renewal.** Where ground is dear, the plots of a block are joined and built higher. Streets stay.
8. **Coast.** Quay length and depth follow the hull of the day. A line for deep hulls is searched over water cost, buoys stand where it bends or is narrow, a light where the most of it is seen.

## 3. The record of a people

`people.ts` explains each field. Craft is ten continuous numbers, so a people may sail well and build badly. `faults()` turns away records that do not hold together (steel without iron, food from afar with no cheap carrier). `habits()` draws eight free choices from the seed when they are not given.

### What can be remixed

| Record | Good as a base for |
|---|---|
| `wet-green-1300` | farming countries without machines |
| `wet-green-1900` | countries of steam |
| `harbour-city-now` | crowded rich ports |
| `steep-rice` | growers of rice on steep wet hills |
| `dry-garden` | town people of dry land |

`mixed(a, b, t)` gives a record between two. Lent parts: `MOVERS` (vehicles), `ERAS` (ways to lay out a field), `strips`, the cost function, `eased`, `faces`. **Still a one-off:** the course of population (`COURSE`), the years of canal, railway and motorway, and the scale of ERAS are typed in `history.ts` and `towns.ts` and should move into the record. The bay region runs from the 1300 record alone; its later ages come from those tables, not from the 1900 and harbour records. That is the largest gap between design and code.

## 4. Rules and their sources

| Rule | Value used | Source |
|---|---|---|
| Market within a third of a day's journey | the law book's 6 2/3 miles; ours by cost of travel, 7.5 km of good way | SEARCH: Bracton and later doubts about him |
| Burgage plots | 1.5 to 3 perches wide, 76 to 140 m deep at Burford; ours 5 to 10 m by 38 to 60 | SEARCH: Slater's method; VCH |
| Strips | 200 m long, 4.6 to 20 m wide, bent like a reversed S; ours 7.5 to 11 m | SEARCH: ridge and furrow surveys |
| Hedges | 1.2 to 5.1 km a km2 today, about 4 on old clay; **ours 13.5 inside enclosed fields of 1900** (COUNTED), too dense: closes average 2.6 ha | SEARCH: UKCEH 2024, Natural England |
| Steps | risers under 2 m; hand-made on 12 to 47 % slopes, beds 2.5 to 5 m | SEARCH: FAO |
| Canal lock | narrow chamber 2.2 by 22.9 m, rise 2 to 4 m; ours 2.4 m | SEARCH: Fraenkel report, Pennine Waterways |
| Railway | ruling grade near 1 in 100; ours eased to at most 1 in 87, bends over 324 m | SEARCH for the grade; curve limit PRIOR |
| Tunnel instead of cutting | past 17 m of depth | PRIOR; the search did not find the rule of thumb |
| Byelaw street | 36 feet wide, alley behind; ours 11 m and 2.4 m | SEARCH: Act of 1858 |
| Height and land price | height elasticity about 0.45 for offices, 0.30 for homes; gradient about -0.25 with distance | SEARCH: Ahlfeldt and McMillen, Ahlfeldt and Barr. Ours falls faster than this |
| Light | 2.08 (sqrt h + sqrt e) sea miles | SEARCH: three light lists |
| Town sizes | rank-size with exponent 1, though tests reject a power law for 1300 to 1600 | SEARCH: Dittmar; Gonzalez-Val |
| Paths worn by use | cost falls with use | SEARCH: Helbing, Keltsch, Molnar 1997 |
| Roads as cheapest anisotropic paths, bridges and tunnels in the same search | as in 2.2 | SEARCH: Galin and others 2010, 2011 |
| Villages by interest maps, ways and homes in turn | as in 2.1 and 2.5 | SEARCH: Emilien and others 2012 |

Also used, all SEARCH: Parish and Müller 2001 (global aims, local limits); Weber and others 2009 (growth on geometry, not on a grid); Vanegas and others 2012 (cutting blocks to plots by boxes); Conzen's Alnwick and later work on burgage cycles and lasting plot bounds; Cesaretti and others 2016 (larger medieval towns were denser); Bird's Anyport (quays move to deep water as ships grow); PIANC 121 and IALA 1023 (channel widths; buoy spacing was not found, ours is OURS); spring-line villages; oasis plots of 2 to 160 m2 in Oman (ours are far larger, near 0.45 ha); Barr 1993. In all 27 sources, none in full.

## 5. Checked

`node --test tests/*.test.ts`, 24 tests. In the grown region: no plot in a stream at any of its edge; no home on a way at 1100, 1300, 1700, 1900 or 2020; no plot on another; every way ends at a place, a way or the edge of the map; grades and bends within what users bear; a canal level but at its locks; spacing uneven; people housed; streets of 1300 still open in 2020; heights fall from the middle; buoys float; plot files pass. These tests found real faults: houses across a brook, a railway through a church, a railway with bends of 53 m, a tower of 320 storeys.

| Counted, bay region | 1300 | 1700 | 1900 | 2020 |
|---|---|---|---|---|
| plots built on | 2 982 | 3 341 | 49 345 | 83 453 |
| bodies housed | 14 400 | 16 400 | 265 500 | 1 180 900 |
| ways between places, km | 144 | 144 | 195 | 208 |
| town streets, km (a bound shared by two built fields is counted twice) | 23 | 24 | 605 | 2 143 |
| fields or closes | 5 933 | 6 410 | 7 887 | 6 234 |
| tallest, storeys | 3 | 3 | 4 | 94 |
| plots over 20 storeys | 0 | 0 | 0 | 3 372 |

## 6. Cost, as counts

At 3024x1890, one ray a pixel, COUNTED by the reference tracer (`tally 2`): a piece counts when it has a pixel to its name, and gets at most one triangle for each eight pixels it covers. These say what a frame shows, not what a graphics card was seen to do; nothing here was timed on one.

| View | Pieces | Triangles needed | Far crowns and hedge cells | Cell reads, all | Cell reads a covered pixel |
|---|---|---|---|---|---|
| `lane` | 39 260 | 578 000 | 715 | 88 M | 20 |
| `canal` | 39 751 | 516 000 | 921 | 32 M | 8 |
| `steps` | 71 892 | 605 000 | 3 698 | 166 M | 33 |
| `air1300` | 18 | 556 000 | 39 499 | 62 M | 12 |
| `air1900` | 47 | 552 000 | 30 750 | 64 M | 12 |
| `rail` | 20 | 325 000 | 12 255 | 62 M | 15 |
| `city` | 107 | 364 000 | 29 710 | 7.5 M | 2 |

- **Dearest item:** reads in far crowns, hedges above all. At 12 to 33 a pixel before any light is asked for, this is over what eight milliseconds can hold; far hedges need one cell for a stretch, not one a bush.
- **Second:** what a scene holds, not what it shows. The reference keeps 4 to 7 million ground triangles and, in the city, 3.2 million of plain houses (125 each) where 364 000 would do.
- **Making a region (processor, one thread, 23 km):** two runs of least-first search over 590 000 cells for each place, some 100 line searches, 4 334 pieces and 7 650 closes, 120 586 plots tested along their whole edge every 4 m. Time grows with places times cells. Here 27 to 60 s, which must run in the background, once.
- **A picture's cover and heights:** one lookup in fields, ways, streets and plots for each ground vertex, 2 to 3.5 million a scene.
- Three settings: reference as here; default with blocks past 170 m and shared hedge cells; cheap with ground tones only past 1 km. **Only the reference is built.**


## 7. What works, what does not

**Works:** plans at every date; ways that follow land with printed reasons; old lines in new plans; three very different countries from one code; lane, stream, viaduct, terraces and dry town as pictures; one unbroken scene from orbit to a lane.

**Does not, or not yet:**

- *City:* towers are our own plain blocks; the tower kinds of `../buildings` are not used. No traffic, few street trees, no lit windows. 3 372 plots over 20 storeys is more than most cities of a million have: the height law needs the published elasticities.
- *City street at eye height:* tried and not good enough to show; frontages are too long and the street is bare.
- *Steps on far slopes* break into dashes where the ground mesh is coarser than a bed. Their mean tone holds, their lines do not.
- *Railway:* its level leans to cuttings by one fixed share, not by cost; the longest bridge is still 1.3 km and the longest tunnel 2.8 km for a line of 15 km.
- *Mills, castles, quarries, managed coppice and commons* are in the plot uses or the text of the brief but are not placed. Orchards are. Irrigated circles and level paddies of flat wet land are not made; only steps are.
- *The clip from orbit* is one scene with no change of level seen, brightness never steps by more than 2.6 of 255 between frames, but the region's edge shows as a straight seam from about 60 to 5 km, and the strips outside it run in rings.
- *The clip of a thousand years* melts between scenes twelve years apart; fields flicker as crops turn.
- *Snow, seasons and night* are not shown; every picture is high summer by day.
- *Bands:* colours are visible light only. Substances and temperatures are not written, against the shared rule on wavelengths.
- *Tide* is a number in heights of quays; pictures all stand at mid tide and boats do not ground.
- *Fields:* closes of 1900 are too small (section 4). Dry gardens are watered in effect, but no channels are drawn.
- *Hedges* follow bounds with no gates. *The town wall* has gaps, not gatehouses.
- *Beside a lane* a faint stepped edge shows at arm's length where the way's bank ends (lower right of `lane.png`).
- *The place shows nobody:* no animals, carts, trains, smoke or washing.
- The comparison with five photographs side by side was **not done**: no photograph could be opened from here. Pictures were judged by eye alone, by the one who made them.

## 8. What the engine must build

| Piece | Exists | Missing | Inputs | Cost |
|---|---|---|---|---|
| Growing a region | `keep.ts`, CPU, once | port to the worker, regions that join | solved land, people, seed | 27 s for 23 km in one thread here; a 187 MB working file, most of it scratch grids |
| Region record | ways, pieces, plots as arrays | packing, octree key by place and year | above | near 120 000 plots; DERIVED 6 MB at 48 bytes each |
| Cover written into pages | `stage.what`, `stage.tone` on the CPU | substances instead of colours (tones here are RGB, against the plan) | region record | 1 lookup a texel when a page is made |
| Heights of ways, quays, steps | `stage.high` | the same as an operator on the land's own map | ways | as above |
| Hedges, orchards, street trees | placed one by one | cells for far hedges | pieces | see 6 |
| Houses far off | plain blocks | stored averages of facades by district | plots | see 6 |
| Night light, traffic, smoke | nothing | all | | |

Order: region worker, record, cover and height operators, hedges, blocks, then the full builder near by.

**Neighbouring regions do not join yet.** Outside the 23 km the ground shows a patchwork with the same mix of covers but no ways or places.

## 9. A people that is not human

The record already allows it; these are the places in the code that would change.

- **No legs, or wings:** `MOVERS.wing` pays nothing for grade, so ways vanish and only landing places are linked. Water then divides nobody, and a town needs no streets.
- **Bodies in water:** `medium: 'water'` must turn the site weights over: `dry` becomes depth, wind becomes current. Not written.
- **Other sizes:** plot widths and street widths are metres for a human now and should be multiples of `body.door` and `body.height`. Not done.
- **Other senses:** a people that smells its way would pay for wind and not for sight; lights and buoys would be scent or sound marks.
- **Shared will:** `share.order` near 1 should lay out whole towns at once from the start.
- **Food not from fields:** `food.land` near 0 lets places stand where only water, ore or warmth decide.

`imaginedPeople` stays off by default.
