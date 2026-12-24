# Planet weather 2: rain, snow, storms and wet ground on real places

23 Dec 2026. Second pass, after `planet-weather.md`. Code: `photoreal/tools/objects/planet-weather/` (Rust and two small scripts, no packages). Pictures and clips: branch `cloud/planet-weather-2-images`.

**What to know first**

- **There is no weather ground any more.** The first pass drew weather on a ground of its own. This pass puts it on the places of `ground-close`, with plants from `living-ground`, grown clouds and noise from `planet-clouds-4`. The only new ground is what weather needs: ruts in a track, a bed cut in the desert, a trampled hollow in a meadow.
- **The air holds properties, not colours:** cloud water and drop size, ice, rain, snow and hail rates, dust and grain size. A band turns them into light, heat, a radar echo or radio loss.
- **Water flows.** Rain soaks in by soil, the rest runs down the real slopes, gathers in threads, fills hollows, spills, carries silt, and leaves dark rims.
- **Nobody drew the rainbow or the light shafts.** Rain bends light by ray optics; clear air is lit only where weather lets light through. Both appear where they should.
- **No photograph could be opened.** Every picture host and every paper refused, as in the first pass. "Compare with real photographs" was therefore **not done**; judgement rests on search summaries and memory.
- Everything is our own CPU reference. **Nothing ran on a graphics card.** Costs are counts.

**Labels.** SEARCH: read only as a search summary. PRIOR: from memory. DERIVED: computed or tested here. FITTED: one constant set to a known result. OURS: our choice. THEORY: nobody has seen it.

## 1. Research

Two rounds, 22 searches. Direct requests to upload.wikimedia.org, commons.wikimedia.org, images-api.nasa.gov, eoimages.gsfc.nasa.gov, nssl.noaa.gov, arxiv.org, staticflickr.com, images.unsplash.com, cs.columbia.edu, ncbi.nlm.nih.gov, wikipedia.org and miami.edu were all refused by this session's network rules. So every row is SEARCH.

### Weather itself

| Source | What it says | What we do with it |
|---|---|---|
| [Raindrop sizes](https://en.wikipedia.org/wiki/Raindrop_size_distribution), [Marshall and Palmer notes](https://phaustin.github.io/a301_eoas/notebooks/week9/marshall_palmer.html) | N = 8000 exp(-4.1 R^-0.21 D) per m3 and mm, from steady rain; poor for the smallest drops | sizes of drops, near and far (`drops.rs`) |
| [Rawls and others' soils, reprinted by TxDOT](https://www.txdot.gov/manuals/des/hyd/chapter-4--hydrology/section-13--hydrograph-method/green-and-ampt-loss-model.html) | how fast soaked soil drinks: sand 236, loam 13, clay loam 2, clay 0.5 mm/h; suction 50 to 316 mm | `flow.rs` soils |
| [Subcloud evaporation, ACP 2023](https://acp.copernicus.org/articles/23/12671/2023/), [UAE rain and virga](https://centaur.reading.ac.uk/100446/1/2021%20Airey%20et%20al%20Desert%20precipitation%20in%20UAE.pdf) | drop size matters as much as humidity; virga in 28 of 105 rain events; rain lands when air below is over half full | shafts that thin with height by rate and humidity |
| [Shelf clouds, The Weather Network](https://www.theweathernetwork.com/en/news/weather/severe/shelf-clouds), [Arcus cloud](https://en.wikipedia.org/wiki/Arcus_cloud) | a wedge joined to the storm's base; smooth above where flow is steady, ragged below; scraps rise at the front | the shelf in `fields.rs`: even tiers on top, torn underside |
| [Lightning branching, Qi and others 2017](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5471227/) | leaders step tens of metres; turns come where space leaders cluster | a channel that turns at every scale |
| [Snow drift thresholds, Li and Pomeroy line](https://www.cambridge.org/core/product/41DC91459A55A5DA3F895F7DF7EA1BE5), [The Cryosphere 2024](https://tc.copernicus.org/articles/18/1287/2024/) | hopping grains stay within centimetres to 15 cm; the lifted part grows with wind cubed | low streams, then thin plumes |
| [Haboobs, Roberts and Knippertz](https://eprints.whiterose.ac.uk/76590/7/Weather_ARoberts_revised2_with_coversheet.pdf), [NOAA](https://www.noaa.gov/stories/haboobs-phenomena-with-unusual-name-is-no-joke) | walls over 1 km high, lobes and clefts, like currents in a tank; 35 to 100 km/h | the dust wall |
| [Valley fog, ACP 2025](https://acp.copernicus.org/articles/25/13493/2025/acp-25-13493-2025.pdf) | 0.2 to 0.4 g/m3 in the core; drops 3 to 5 um aloft, up to 18 um at the ground | fog water and drop size |
| [Inside a hurricane, Houze 2010](https://www.atmos.washington.edu/MG/PDFs/MWR10_Houze_CloudsTropCyc.pdf), [eye and hub cloud, Frontiers 2022](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2022.1062465/epub) | the wall leans outward like a stadium; a hub cloud about 3 km high with a clear moat | the hurricane's eye |
| [Tornado without funnel, NOAA](https://spc.noaa.gov/faq/tornado/nofunnel.htm), [funnel cloud](https://en.wikipedia.org/wiki/Funnel_cloud) | the funnel is water condensed by low pressure; debris often shows first | funnel and debris are two separate things |
| [Dust devils, Jackson and others 2025](https://arxiv.org/abs/2507.03643), [radius and height](https://ar5iv.arxiv.org/html/1910.14135) | metres wide on Earth, hundreds on Mars and kilometres tall | two sizes, one field |
| [Freezing rain, Jones 1996](https://apps.dtic.mil/sti/pdfs/ADA310659.pdf) | ice of density 0.92, clear, nearly without bubbles; run-off makes icicles | glaze as a clear coat with a little milk |
| [Hailstone shapes](https://par.nsf.gov/biblio/10279387-hailstone-shapes) | squat, short over long axis 0.4 to 0.8; most under 5 cm | hail bodies at 0.8, lumpy |
| [Leaf drips by species](https://agris.fao.org/search/es/records/65df7f194c5aef494fe2f3ea), [dew on grass](https://arxiv.org/abs/2504.08765) | drip size set by contact angle; first dew is 5 to 20 um and grows by joining | beads of 0.3 to 4 mm, hanging drops 2.2 to 4.8 mm |
| [Rings from drops, JFM 1988](https://resolve.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/gravitycapillary-rings-generated-by-water-drops/329DFD5008A3D8E83EB4D01FAC19ED51) | gravity and surface tension both matter; more rings with time | the first pass's exact small waves, kept |
| [Falling drops on any world, Loftus and Wordsworth 2021](https://ar5iv.labs.arxiv.org/html/2102.09570) | largest drop hardly depends on the liquid; Titan's about twice Earth's | one law for all liquids |
| [Titan darkened by rain, JPL](https://www.jpl.nasa.gov/news/cassini-sees-seasonal-rains-transform-titans-surface/) | dunes went dark after clouds passed, then dried | wet Titan ground by the same law as soil |
| [Mushballs on Jupiter, Guillot and others 2020](https://deepblue.lib.umich.edu/handle/2027.42/156131) | ammonia melts ice high up; two parts water to one of ammonia | Jupiter picture, labelled |

### How others draw it

| Source | What makes it look good, method, cost | Wrong or missing for us | We take |
|---|---|---|---|
| [Garg and Nayar, Vision and Rain](https://www.cs.columbia.edu/CAVE/publications/pdfs/Garg_TR04.pdf); [rain rendering for tests, 2020](https://arxiv.org/pdf/2009.03683) | a drop is a wide lens, brighter than what is behind it; it covers a pixel for at most 1.2 ms of the exposure | measured for one camera | streak strength = drop width over the path it draws; glints that beat with the drop's own shaking |
| [Zhang and Voss 2006 on wet sand](https://web3.physics.miami.edu/~voss/ken/RefPapers/056_ZV_AO_2006.pdf); [Lekner and Dorf 1988](https://www.wgtn.ac.nz/scps/staff/pdf/darkerwhenwet.pdf); [Wetness and Color, 2017](https://openaccess.thecvf.com/content_cvpr_2017/papers/Shimano_Wetness_and_Color_CVPR_2017_paper.pdf) | darkening needs both the film and water between grains | - | both effects, by wavelength |
| [Wet materials, Jensen and others 1999](https://groups.csail.mit.edu/graphics/pubs/wet_materials_egwr99.pdf); [Drying, Yale](https://graphics.cs.yale.edu/sites/default/files/drying_materials.pdf) | patterns of drying sell the picture | offline | drying from the high points |
| [Tatarchuk 2006](https://advances.realtimerendering.com/s2006/Tatarchuk-Rain.pdf); [GPU rain](https://classes.cs.uchicago.edu/archive/2022/fall/23700-1/papers/gpu-rain.pdf) | everything is wet at once | city, painted puddle maps | the list of parts |
| [Red Dead Redemption 2, Bauer (report)](https://dtf.ru/id17412/62607-kak-v-red-dead-redemption-2-ustroeny-vizualnye-effekty) | one world weather map drives cloud and rain fog | the bow is a separate light | one field for all; no separate bow |
| [Nubis Cubed 2023](https://www.guerrilla-games.com/read/nubis-cubed), [Nubis Evolved](https://www.guerrilla-games.com/read/nubis-evolved) | stored blocks with finer detail added on reading; inner glow at almost no cost; the older system under 2 ms on a PS4 | shapes from fluid runs, not from a planet's weather | blocks plus noise; light led through cloud by a decay law |
| [Ghost of Tsushima](https://blog.playstation.com/2021/01/12/how-stunning-visual-effects-bring-ghost-of-tsushima-to-life/), [How developers make rain](https://www.pcgamer.com/how-developers-make-perfect-rain-in-games/) | wind moves everything together; rain is often overdrawn so that players see it | overdrawn rain is a fault here | one wind |
| [Twisters, ILM 2024](https://blog.siggraph.org/2024/12/the-special-and-visual-effects-behind-twisters.html/), [befores and afters](https://beforesandafters.com/2025/05/16/twisters-what-went-into-a-storm) | funnel, wall cloud and shelf are separate parts, chosen from footage; light through cloud is computed | fluid runs of hours | the same parts, as closed forms |

Nothing usable was found on: how wet films behave in current engines, hoar frost on grass, width of lightning channels, icicle spacing.

## 2. One field, one light, one ground

```
climate map (stand-in: climate.rs)  place, season, hour, stir -> temperature, dew point, cloud base, freezing height, rain, what lands, snow or glaze, wind, fog
        |
fields.rs   what is in a cubic metre at a place and time: water, ice, rain, snow, hail, dust, and their sizes
        |---> optics.rs   by band: light taken, light turned, heat, radar echo, radio loss
        |---> air.rs      one march for star, sky, ground light, lightning; shadow and dimness for the ground
        |---> streak.rs   drops, flakes, hail near enough to see
state of the place (skin.rs: State)  rain now, fallen, minutes since, drying, snow, glaze, frost, dew
        |---> flow.rs     soaking, run-off, hollows, threads, damp rims, silt
        |---> skin.rs     what each surface point becomes
ground-close: World.over, World.pond, clear bodies  <--- all of it enters here
```

**Hooks in `ground-close`** (small, unused unless weather is there): `Over` (coat a surface, share of the star's light, slopes of water, foam), `Pond` (a sheet of water with silt), clear bodies (drops, icicles, hail), `gather` (light, sky share and distance kept apart), heights on a level grid. `planet-clouds` and `ground-close` got a `lib.rs` so that others can read them.

**The climate stand-in.** `Site` holds latitude, height, yearly mean and swing, wind, rain, humidity. `mood()` returns the numbers. What `planet-climate` must supply is exactly `Site` plus `stir`, a 0 to 1 number from the moving weather field: calm high to deep low or strong heating.

| Place, time | Air, C | Cloud base, m | Freezing, m | Storm top, m | Rain at base / landing, mm/h |
|---|---|---|---|---|---|
| Moor, October low | 7 | 255 | 1090 | 4500 | 0.5 / 0.4 |
| Plain, June evening | 27 | 656 | 4125 | 14 200 | 61 / 53 |
| Wash, August | 29 | 1616 | 4470 | 11 400 | 21 / 9 |
| Pass, January low | -6 | 372 | 0 | 4500 | 0.2 / 0.1, snow |
| Tropics, July | 31 | 321 | 4700 | 14 900 | 121 / 117 |

DERIVED from the stand-in; not checked against stations. **Not everything in a shot comes from it yet:** the rates and hours of the before-during-after sets, storm positions, dust, fog levels and drifting snow are set in `shots.rs`.

**The same storm from anywhere.** `shelf`, `shelf-air`, `shelf-orbit` and the band sheet read one `Front` with the same numbers. A test holds that coarse and fine reading agree in mean extinction within 12 %.

## 3. What is in the air

| Field | Built from | Numbers and source |
|---|---|---|
| `Deck` | broad swells, seven octaves of smooth noise, torn scraps at .62 of the base, rain in bands slanted by the wind | 0.3 g/m3, 9 um (PRIOR) |
| `Front` | a line bent by outflow; shelf in tiers, lip at .30 of the base; ceiling; towers; ice roof with pouches; shafts that slant and dry; graupel above freezing | water 1.1, ice 0.6 g/m3 (PRIOR); drying `1 - 5.2 h (1 - rh) R^-.42` to the power 1.5 (FITTED to `drops.rs`) |
| `Twist` | a bent axis, a funnel, threads wound faster near the middle, a separate skirt of debris or spray, a hollow sleeve | width and strength OURS |
| `Cane` | spin law, eye wall leaning about 40 degrees, two-armed bands in a logarithmic spiral, shield, hub cloud and moat | plan after Houze; sizes PRIOR |
| `Fog` | a level that heaves, billows, and a sheet that spills over the upwind crest and dries as it sinks | 0.22 to 0.25 g/m3, 6 um (SEARCH); drying over 330 m of fall (OURS) |
| `Blow` | streams 16 cm deep, plumes thinning as height to -0.9, gusts | start at 6.5 m/s (PRIOR); amount OURS |
| `Wall` | a current's head: nose, brow, lobes, billows that roll back | 0.22 g/m3 near the head (OURS, no measurement found) |
| `Grown` | thermals of `planet-clouds/grow.rs` | theirs |

**Light.** Up to seven turns of light are summed with widening lobes (idea of Wrenninge's octaves, PRIOR), on top of an even part let down through the cloud as 1 / (1 + 0.12 depth) and spread sideways. Fine lumps shade themselves by three extra samples. Clear air's own light is multiplied by what the weather lets through at each step: that is where shafts come from. Lightning is a row of lamps along the channel whose light decays through the cloud (APPROXIMATE, still not set against a path tracer).

**Rain light** (`Bow`): rays through a round drop, reflected once and twice, Fresnel shares, blurred by the sun's width and the drops' own waves (0.42 degrees, OURS). First bow at 42.2 in red, second visible in `tornado`. Exact in place; no flattened drops, no extra arcs inside.

**Drops near the lens** (`streak.rs`). Each drop's streak is its fall, wind and exposure time; its strength is its width over the path it draws. Its brightness is the mean of 160 rays bent through it into the real sky and ground behind, so rain shows against dark trees and hides against sky, brightest toward the light. Shaking at `sqrt(8 s / rho r^3) / 2 pi` turns a second (Rayleigh, PRIOR) makes the beads along a streak. Landing drops over 1.4 mm throw 5 to 13 small ones.

## 4. Water on the ground (`flow.rs`)

1. **Soaking** by Green and Ampt, minute by minute, for the soil's own numbers. Tested: what soaks and what runs add up to the rain.
2. **Hollows**: the first pass's exact tree of nested hollows, on a level grid of 1024 x 1024 at about 1 cm and a wider one of 768 x 768.
3. **Threads**: every cell hands its water to its lowest neighbour over the brim-full ground; depth and width follow Manning's law for a rough bed.
4. **Shore**: water is its own sheet at pixel size, below the ground where it is dry, so the edge is where two real surfaces cross. Stones and grass stand in it.
5. **Rim**: height over the nearest water against how far that soil draws water up (3 cm in sand to 16 in clay, PRIOR).
6. **Silt**: by soil; it hides the bed with depth and leaves a pale film where a pool stood.

A trodden track drinks a tenth of what the wood beside it does. That alone puts the puddles in the ruts.

**What a surface becomes** (`skin.rs`): spots of the first drops that grow until they join (share `1 - exp(-mm / .35)`, OURS); film and soaked pores by wavelength; beads on leaves; drying that starts on edges and crests and ends in hollows, up to 50 times slower; hoar on what sees the sky; clear ice with trapped-air milk; snow on what looks up.

## 5. Bands

`planet-weather bands` draws one storm from the ground and from orbit in five ways: visible; near infrared (1.6, 1.25, 0.86 um), where the ice roof goes dark; 10.8 um as brightness temperature; radar; loss at 10 GHz. Nothing in the field changes. Sources of the constants are in `optics.rs` (all PRIOR). **Missing:** ground spectra beyond visible (a flat value is typed in), absorption by gas, radio glow. The places with plants are visible only, because `ground-close` and `living-ground` still hold three colours.

## 6. Cost

Everything here is COUNTED by our own code or DERIVED from those counts. **No timing on a graphics card exists.** A frame of 3024 x 1890 has 5.7 M pixels.

**The march.** Reads are of one 128^3 noise block (RGBA, 8 MB at 8 bits); a sample also reads the light grid 3 times. Counts are means over all rays of the full-size pictures, sky and ground alike.

| Scene | Clear steps a ray | Lit samples | Extra for fine shade | Noise reads a sample | Noise reads a ray, about |
|---|---|---|---|---|---|
| Rain on the moor | 0 | 38 | 9 | 19 | 890 |
| Moor after rain | 6 | 15 | 7 | 18 | 400 |
| Shelf cloud | 6 | 35 | 10 | 21 | 950 |
| **Shelf cloud, cheap** | 6 | 13 | 0 | 17 to 21 | **250** |
| Tornado under its storm | 0 | 100 | 14 | 21 | 2400 |
| **Tornado, cheap** | 0 | 38 | 0 | 17 to 21 | **720** |
| Dust wall | 22 | 10 | 9 | 16 | 300 |
| Blizzard | 0 | 46 | 19 | 23 | 1500 |
| Fog over a ridge | 4 | 108 | 9 | 12, and 16 height reads near the crest | 1400 |
| Hurricane from orbit | 10 | 10 | 5 | 40 | 600 |

With the plan's one marched ray for 16 pixels, that is **25 to 150 noise reads a pixel at the default and 16 to 45 at the cheap setting**; the shelf is 59 and 16. The dearest case, a storm filling the sky, is too much. The largest item is the seven octaves of noise in each sample, and the cure is to keep the broad ones in the cloud columns and read only the last two or three near the eye. That should bring a sample to 4 to 6 reads (an estimate, not tried).

**Cheap setting** (`CHEAP=1`): steps 2.4 times longer, detail finer than 2.5 pixels dropped, no fine shade. Side by side in `compare-shelf.png` and `compare-tornado.png`. Mean difference 1.2 of 255 for the tornado and 5.3 for the shelf. It keeps the shapes, but **cloud edges are visibly grainier and the shelf is a little darker and flatter**. It looks right only once the last frame is reused to smooth it, which this reference does not do.

**The ground.** At first hit: wet skin about 120 operations and 2 reads (hollow, height over water); pool level 1 read, ring tile 3, one mirror ray with a depth march of about 12 reads. Pools covered 4 to 64 % of the near patch here. In heavy rain on the moor that is about 6 reads a ground pixel, and 15 more where water stands.

**Drops drawn one by one** at 1600 x 1000: 5000 to 82 000 in rain, 300 000 to 520 000 in snow. That is a reference: most are under a tenth of a pixel wide, and the march already holds their light. Keep the few thousand strongest.

## 7. What we must build

Paths under `photoreal/src/`; S is `shaders/photometric/`. The table of the first pass still holds for the wet film, rings, bow and streaks. New or changed:

| Piece | In our code already | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest; better |
|---|---|---|---|---|---|---|---|---|
| Weather record | `CloudColumn` in the plan, 2.6 | add hail, dust, snow line, shelf strength, edge distance and slant | flow, land | 4 more bytes a texel | in weather-roll | all | climate | - |
| Storm shapes | `fields.rs` as reference | port as column source and near blocks | record, seed | one 128^3 noise block, shared | section 6 | under 60 km | cloud march | columns; blocks |
| Shafts and lit air | froxels `S/dust-volume-march.wgsl:71-117` | rain, dust, mist and clear air in one grid | record, star depth | none new | one star-depth read a step | below cloud | star depth | half the slices; all |
| Water levels | `flow.rs` | worker port, per ground page | page heights, soil, run-off | 2 x 2 B a texel, four pages: 16 MB | about 2 s of a core a page of 1024 (MEASURED here for both grids together, CPU, not tuned); again only when run-off changes by 1 mm | under 100 m | ground pages | hollows only; with threads |
| Water sheet | none | depth test of level against ground in the surface pass | levels | none | one read, one mirror ray | under 100 m | trace | sky mirror; traced |
| Wet, icy, snowy skin | `skin.rs` | one shared function in the surface light pass | state, hollow and edge of the page | none | about 120 operations, 2 reads | under 5 km | pages | film and snow only; all |
| Beads, hanging drops, icicles | `skin.rs`, `stage.rs` | beads as bent normals; drops as small instances | seed | 1 MB of lists | under 3 m | plant pass | none; both |
| Streaks and splashes | `streak.rs` | instanced quads | time, wind, exposure | none | as first pass, splashes about 5000 quads | under 26 m | depth | three layers; drops |
| Lightning | `bolt.rs` | lamps in froxels, lines in the raster pass | seed, time | 20 kB | 8 lamps a froxel | storms | froxels | flash only; channel |

**Build order:** 1 weather record and storm columns. 2 lit air with rain and dust. 3 wet skin and film. 4 water levels and sheet. 5 streaks, splashes, rings. 6 snow, frost, glaze. 7 shelf, twisters, fog over ridges as near blocks. 8 lightning.

**A correction to the plan:** `planet-architecture.md` 2.6 stores rain at the column. Rain must also carry its slant and how much dries on the way, or shafts stand upright and all reach the ground. Two more bytes a texel.

## 8. Rounds

Small pictures of every round are in `rounds/` on the images branch; the first number is the round.

| Round | Worst faults seen | Cause, and what was done |
|---|---|---|
| 1 | rain skies blown out; white sparkle on every wet stone; pools glow beige under trees; storm front lit like a wall of foam; no funnel, no bow, no fog | one meter for all light; a mirror left to chance. Wet surfaces now follow their mirror for every sample; silt is lit by what its spot really receives; clear air stands in the storm's shadow; things finer than the light grid announce themselves |
| 2 | drainage in rings round the camera; storm cut off by its box; rain cells all alike and none above the cloud's foot; waterspout in a white void | heights were read from the camera's own mesh, now from the ground on a level grid; ends and tails for the storm; graupel aloft (found on the **radar** sheet, not by eye); clouds had been grown at the planet's pole, where east has no meaning |
| 3 | hurricane hidden behind a flat sea, its shield a perfect disc; valley fog missing; lightning drowns the scene; dust soft as wool | round sea and round air; torn outflow; a zero divided by zero and a step of the wrong sign; light in true proportion to the stroke; ten times more dust at the head |
| 4 | a grey ring near the horizon from orbit; ridge fog with a seam; hanging drops the size of plums; forest too dark to see its puddles | distances were capped at 1000 km; the crest is now a weighted mean; nothing hangs nearer than 0.75 m; the wood stands back from the track, as woods do |
| 5, small | glaze without light; drying rock without contrast; sand like paper; iron rain invisible in its own glow; blizzard still too even | low sun for ice; more pore space in weathered granite; ripples and grit; falling iron is cooler than the deep it falls into, so it stands dark; stronger gusts |

| 6, full size | pools ended on a straight line; steps like stairs along the shore; a rainbow and three storms crashed the tracer; a line across the hurricane; hail made of glass; a pale band over the storm from the air | the wide and fine water patches are joined, and the shore is where the level meets the finer ground; rays without a direction are dropped; fine shade fades with distance instead of switching off; hail is milky; clear air behind weather was counted twice |

It got worse twice. A first cure for the seam in the ridge fog buried the whole view and was taken back. A brighter flash made the storm front look like snow.

## 9. Faults of the first pass

| Fault named in the brief | Now | Pictures |
|---|---|---|
| 1 Smeared, clay-like ground of one kind | six real places, two more for storms and dust | all |
| 2 Puddles as flat cut-outs | real hollows, threads, soaking by soil, damp rims, silt, rings that grow and fade, true reflections | `track-rain`, `wash-rain`, `wash-after` |
| 3 Fronts like folded curtains | shelf in tiers with a torn underside; uneven slanting shafts that fade in dry air; light through gaps | `shelf`, `virga`, `bow`, `lightning` |
| 4 Lump trees and streaked cloud by the bow | grown trees; no streaks; two bows | `bow`, `tornado` |
| 5 Blue spot in the blizzard | gone with the old march; streams, plumes and an uneven far view | `blizzard` |
| 6 Even lines of rain | streaks by exposure, size and wind, lit by what each drop bends | `leaves`, `moor-rain`, `monsoon` |

## 10. What still gives it away

1. **No photograph was set beside ours.** This remains the largest risk.
2. **Rain over a bright sky is nearly invisible.** True to life, but people expect to see it. Only dark backgrounds show the streaks.
3. **Rain skies are too plain.** A deep deck under heavy rain is one grey; real ones show faint darker bellies.
4. **Cloud edges are grainy** in broken decks at full size, and the shelf's upper edge is lumpier than the smoothest real ones.
5. **Water still arrives all at once.** Threads have the right place, depth and width, but do not lengthen over time; the flood's surface is a closed form, not a flow, and carries no branches.
6. **Glaze is a coat, not a thickness.** Twigs do not grow fatter; icicles are few, because only edges that a ray from below finds can carry them. Frost has no needles, only colour and sparkle.
7. **Snow on stones is painted**, up to a few centimetres deep in truth and none in outline. On the ground it is real height.
8. **Plants do not bend** under rain, wind or snow, though `living-ground/sway.ts` could do it.
9. **Drops hang where rays find an edge**, not at leaf tips; none run along branches.
10. **The waterspout and tornado are symmetrical in their threads**; no smaller vortices, no flying debris one by one.
11. **The hurricane's bands are too smooth at 1 km**, and its sea has no swell or whitecaps.
12. **Hand-set amounts** remain (section 2). The climate stand-in is not yet the source of every number.
13. **Lightning's decay in cloud** is unchecked, and the ground is not lit by the stroke itself, only by the lit cloud.
14. **Places with plants work in visible light only.** The band sheet covers the air.
15. **Venus, Jupiter, iron and diamond** are studies of light in a volume, with no ground detail. Iron and diamond are THEORY; so is most of what Jupiter's picture shows below the cloud tops.
16. **In the rain clip, light jumps between frames** as cloud shadows come and go: frames lie 37 seconds apart (largest step 30 of 255 in mean brightness; 14 in the storm clip, 7 in the fog clip). Clips are only 652 pixels wide.
17. **No clip from pebble to orbit.** One storm is shown from below, from an aircraft and from orbit as stills.
18. **Snow with large flakes over a bright sky** (`sleet`, `pass-snow`) is too dense and even.
19. The diamond picture is nearly empty: specks in a glow.
20. Far grass in the meadow is noisy, and the tor's blocks are the ground job's own, still a little like masonry.

**Next pass:** photographs; `planet-climate`'s maps in place of the stand-in; ice and snow as real thickness on twigs and stones; plants that bend; threads that grow with time; the band sheet for a whole place.

## 11. Files and commands

| File | What |
|---|---|
| `climate.rs` | stand-in for the climate maps |
| `fields.rs` | every kind of weather |
| `optics.rs`, `bands.rs`, `bands.py` | bands |
| `air.rs` | light through weather |
| `flow.rs`, `wet.rs` | water on the ground; wet reflectance, hollows, rings |
| `skin.rs` | surfaces |
| `streak.rs`, `bolt.rs` | things near the lens; lightning |
| `places.rs`, `plants.ts` | places and their plants |
| `stage.rs`, `shots.rs` | one picture; all pictures |
| `drops.rs` | six liquids, unchanged |

```sh
cargo build --release && cargo test --release
(cd ../ground-close && node land.ts dry)                         # for the fog scenes only
for p in track moor meadow plain wash pan; do target/release/planet-weather grid $p; node plants.ts $p ../living-ground; done
sh all.sh out/pictures 0.8334 10 $(target/release/planet-weather list)     # one after another; a wood or meadow needs 6 to 10 GB
target/release/planet-weather film clip-rain DIR 72 0.4 6
target/release/planet-weather bands DIR && python3 bands.py DIR bands.png
CHEAP=1 target/release/planet-weather draw shelf out.raw 0.8334 10          # the cheap setting
```

**What this pass took away:** `falling.rs` and `lying.rs`, which tied weather to the first pass's own ground. `one-world/world` on this branch used them and **no longer builds here**; it still builds on `cloud/planet-weather`. The weather has one path now, through `ground-close`.

**Not used from the brief's list:** `ground-history` directly (its state feeds `ground-close`'s kinds, not these places) and `ocean-2`'s water module: pools use the same physics with their own small constants, and the sea in `waterspout` is a simple rippled sheet. Both should be joined next.

**Tests.** All 26 here pass, and all 24 of `planet-clouds`. In `ground-close` 9 pass and **4 fail**: `no_repeats`, `same_colour_at_every_level` (pavement), `every_kind_makes_a_closed_body` (rock salt), `stones_touch_what_is_drawn` (spot-1m). The same four fail in an untouched copy of `cloud/ground-close` at a56d07df, so they belong to that job.

**Downloads to ask for:** network access to upload.wikimedia.org, images-api.nasa.gov, eoimages.gsfc.nasa.gov and nssl.noaa.gov for photographs; arxiv.org, journals.ametsoc.org and advances.realtimerendering.com for the papers above.
