# Planet clouds and weather

23 Dec 2026, fourth pass. Sources: `cloud-rendering-review.md`. Code: `photoreal/tools/objects/planet-clouds/`. Pictures: branch `cloud/planet-clouds-4-images` (earlier passes: `-3-images`, `-2-images`, `cloud/planet-clouds-images`). **Fourth pass, newest: section 11. Fog: 11.3. Third pass: section 10.** Where sections differ, the later one holds. Labels as in `COMMON.md`; OURS marks a choice of our own.

## 1. In short

Noise does not decide the weather here. A small simulation does.

1. **Simulate** the moving, wet air of the planet on a coarse grid, from its record, land map and seed.
2. **Sharpen** it by following the air backward from every fine point. Fronts, comma storms and dry slots appear by themselves.
3. **Turn each column of weather into four cloud layers** (low, deep, middle, ice) with the pattern that kind of air makes, and store them on nested pages. Storms and cumulus are placed one by one.
4. **March air and cloud together**, ten wavelengths at once, from orbit to standing height, with one field.
5. Near the eye, mean density becomes **solid billows**, carved from all sides of each heap above one flat base.

## 2. The simulation (`gcm.rs`)

| | |
|---|---|
| Equations | hydrostatic flow with temperature, water and surface pressure; 9 levels, 192 x 96 columns |
| Heating | relaxation toward a temperature set by the record (Held & Suarez form); thin levels near the ground |
| Water | evaporation from sea and wet land, mixing, convection that relaxes toward the lifted parcel, condensation, drying of falling rain |
| Land | height, sea, wetness from `planet-surfaces`; cold water west of continents in the trades |
| Exact | nothing. Mass is kept within 2 % over four days (test) |
| Left out | real radiation, clouds acting on heating, seasons and day, moving sea, mountain waves |

**Same bits everywhere.** Fixed step counts; own `exp`, `ln`, `sin` from + - * / only; no fused operations; each thread writes only its own rows. The test compares one thread with four, bit by bit. Not yet run as WASM. The one library call left is in the fine page (`atan2`, `asin`, `powf`, `exp` on doubles), which can shift a texel by rounding but cannot change the weather.

**Beside Earth** (28 simulated days; Earth values typed from memory, PRIOR; sheet `climate-earth`)

| | Model | Earth |
|---|---|---|
| Jets | 45 and 40 m/s near 200 hPa | 30-40 m/s |
| Trades, surface | -6 to -10 m/s | -6 m/s |
| Rain at 7 N | 11 mm/day | 6 |
| Rain near 50 degrees | 2 | 2.5-3 |
| Dry belts, middle air | humidity 20-30 % | 20-30 % |
| Cloud cover, global | 0.66 | 0.65-0.69 (ABSTRACT) |
| Low, middle or deep, high cover | .56, .14, .19 | .35, .27, .37 (as seen from above, ABSTRACT) |

Weak: tropical rain is too strong and too narrow; the southern trades too strong; too little high cloud; the 80 N cap is overcast.

**Mars** runs in the same code with its own record. The **hot giant** needed 64 x 32 columns and a smaller step; at 128 x 64 it became unstable. Its winds reach 4 km/s, at the top of the published range (PRIOR), and it is **theoretical**. **Venus and Titan are not simulated:** their decks are written from published structure.

## 3. The fine page (`weather.rs`)

For each fine point, at four levels, air is followed back 36 hours in 90-minute steps through the stored winds.
- It carries the water it had, never above saturation on the way, drawn slowly to the model's own value. This gives the filaments.
- It sums the condensation the model made along its path, fading over 4 to 10 hours. This gives cloud water, and long-lived anvils.
- Its position 12 hours ago is where the largest noise is read.

Second pass, three additions:
- **Threads.** Noise is averaged along the streamline through each point (line integral convolution) over about five of its own lengths, at 330, 150 and 70 km. Texture then follows every bend of a front or comma. This cured the blotches of one size.
- **Small eddies.** Before the simulated wind takes over, a point is carried back about ten hours through a swirling flow without sources, 620 to 135 km across, speed growing as the cube root of size. Strength 1.5 m/s at the largest is OURS.
- **Squeeze.** The page stores how much the flow has compressed the pattern, so octaves too fine for a texel are dropped and counted.

**Hurricanes** are smaller than the grid. They are placed where the simulated state allows: warm sea, moist middle air, little shear, 13 to 26 degrees from the equator. A Holland vortex is added to the wind, so nearby air winds in. The cloud of the core is drawn by rule in the storm's own frame (`cyclone.rs`, section 10). The best three places are taken, so there are always three: a simplification.

## 4. From weather to cloud (`clouds.rs`)

| Layer | Kind | Cause in the page | Pattern |
|---|---|---|---|
| Low | closed cells | strong inversion, sinking dry air above | cells of 21 and 38 km; depth of water grows as the square of height, so centres are bright and rims thin; lumps of 5.5, 2.4 and 1.1 km on top |
| Low | closed turning to open | the same sheet as it thins | the pattern turns inside out: rims fill, middles clear, corners stand tallest; cumulus is called to the rims |
| Low | streets, open cells | cold air over warm water with wind | lines along the wind first, then rings of 32 km, cloud on the walls |
| Low | cumulus | moist air near the ground | placed one by one in families 23, 11, 5.2, 2.5 and 1.2 km apart, every size within each; a main heap and four to seven lesser ones strung along the wind; small ones crowd round large ones; gathered in rows, shower rims 42 km wide and patches; each lives 20 minutes to 2.6 hours |
| Deep | fronts | condensation along the path, moist middle air | sheets drawn out by the threads, with bursting cells at 13 km |
| Deep | towers | simulated rain over warm ground | a cluster, the strongest through the ice, and a line of younger ones behind, each lower; carved from all sides; rain below |
| Middle | altocumulus, altostratus | moist middle air near fronts; lee of ranges | patches rippled at 6 km across the shear |
| Ice | anvils | each storm, 170, 72 and 30 km apart | thick and rounded against the wind, thin and combed down it; other ice cleared round them |
| Ice | cirrus | moist high air | true stretched noise along the high wind; near by, tufts with trails that bend as the crystals fall |

- **Light is kept between levels.** Texture too fine for a texel enters as its mean light. Mean cloud albedo at 1.5, 6 and 24 km texels agrees within 7 % for five kinds of weather (tests). The first pass tested one kind; the new cases failed by up to 18 % and were corrected.
- **Heaps.** The page stores how deep inside its own heap each column is. Within about 100 km, billows eat inward from that hull. The base is not moved, so all bases stand at one height. APPROXIMATE.
- **Motion.** As before: a pattern is born each half life (24 h large, 6 h small), drifts with the wind, and is weighted by sin(pi age / life).

**Compared with a real cloud map.** NASA's Blue Marble cloud mosaic (visible light, 10 km texels) was found in a public package and used for study only; it is not in the repository. `spectrum.py` measures both. The mosaic's grey is not calibrated albedo, so the comparison is of pattern, not of absolute light.

| Latitude | Brightness at 10, 50, 90 %: mosaic / ours | Drawn out at 75-600 km (0 round, 1 lines): mosaic / ours | Slope of spectrum: mosaic / ours |
|---|---|---|---|
| 15 S - 15 N | .00 .11 .53 / .02 .11 .44 | .38-.39 / .33-.39 | -1.4 / -2.1 |
| 15 - 35 N | .00 .05 .47 / .01 .07 .32 | .36-.41 / .34-.44 | -1.3 / -2.2 |
| 35 - 15 S | .00 .12 .51 / .01 .11 .65 | .42-.55 / .44-.49 | -1.3 / -2.5 |
| 35 - 60 N | .00 .18 .60 / .01 .07 .46 | .44-.47 / .41-.43 | -1.5 / -2.5 |
| 60 - 35 S | .02 .33 .62 / .01 .18 .70 | .49-.56 / .42-.45 | -1.3 / -2.4 |

(Ours is measured at slightly larger scales, 94-786 km, because our map is coarser.) Before the threads the drawn-out numbers were .26-.40, so the shape of the weather now matches. Still wrong: too little fine texture between 40 and 1000 km at every latitude, made a little worse by the softer edges of round 7, and too little cloud at 35-60 N.

## 5. Light (`render.rs`)

- Air: tables solved by `planet-atmospheres/cheap.py`. All orders of scattering.
- Cloud: the same job's three-part source, fitted to path tracing (17 % direction error, 5 % flux on slabs). Its two depths, toward the star and onward, are marched through the same field. Thin decks far away are integrated in closed form instead: sampling them made speckle and lost light.
- Sun colour through the air is read at every height, so cloud tops turn red at the day-night line with nothing added.
- Sky light and sea light on cloud are cruder: -19 to +13 % in that job's tests.
- Under cloud, ground keeps a diffuse share 1 / (1 + 0.1 tau mu).
- Lightning: point sources of about 0.7 to 7 MJ of visible light within a one-second frame (PRIOR range 0.1-10 MJ), thinned by a decay in distance. The spread law is OURS and unchecked.
- **Camera:** white balance on the planet's own star, 3.5 % of light in lens and eye glare, exposure, a film curve. Stars are at true brightness, so they vanish beside a sunlit planet, as in real photographs.

- **Dust** (Mars): the single-scattering share now dims every order of light, so dust is ochre and not grey.
- **Airglow:** a green layer near 96 km, 6e-5 cd/m2 overhead (about 300 rayleigh, PRIOR), exact path through the shell. `planet-aurora` owns the real one.

**Brightness near full phase, first pass, not measured again** (DERIVED, colour bands of linear sRGB, against DSCOVR EPIC's 0.28 at 443 nm and 0.22 at 680 nm, ABSTRACT): see section 9. The brief's 0.43 is a value extrapolated to exact full phase (PRIOR); a spacecraft that sees Earth almost full measures much less. We compare with the measurement.

## 6. What we must build

Paths under `photoreal/src/`. M is `shaders/photometric/dust-volume-march.wgsl`.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Climate worker | `gcm.rs` here, native | WASM build; stage in the worker of `planet-kinds` | record, land map, seed | 6 fields x 9 levels x 18k columns x 17 times: 34 MB at 16 bits while working, dropped after | about 14 s a simulated day on one core (measured on a shared 2.1 GHz server, so rough), so about 6 minutes for a cold start of 26 days | planet over 20 px | land maps | 128 x 64, about a third of the time / 192 x 96, kept running |
| Fine page | `weather.rs` | GPU compute version | history | 1024 x 512 x 37 channels x 16 bits = 39 MB; the pictures use 2048 or 1536 wide | 4 levels x 24 steps x 192-384 history reads a texel; about 140 CPU seconds here at 1536 x 768 | over 20 px | climate | recompute a sixteenth a frame / only the seen side |
| Column pages | `clouds.rs: column` | compute pass; page cache | fine page, land, seed, clock | 16 channels x 16 bits; four pages of 1024^2 = 134 MB; packed to 8-16 bits about 80 MB | 60 to 200 noise reads a texel, once per texel and per minute of weather | over 20 px; finer pages under 1000 km | fine page | two pages / four, blended at the edges |
| Cloud primitive | march of prims (`shaders/photometric/volume/vt-sample.wgsl:678`), kinds 1-4 (`photometric/volume/layout.ts:62`) | a kind SKY: a shell whose density is read from pages | pages | 1 prim | see below | over 1 px | AIR prim of `planet-atmospheres` | fewer steps, reprojected / full |
| Billow block | none | one repeating 128^3 texture, 4 channels at 8 bits | fixed seed | 8 MB | up to 6 reads a sample within 100 km | under 100 km | - | 3 octaves / 6 |
| Star depth | light groups and shadow bricks (`vt-sample.wgsl:338, 350`) | a depth map toward the star for the seen area, two channels: distance and depth | star direction | 4 x 512^2 x 4 B = 4 MB | replaces most shadow reads | always | cloud prim | map only / map far, short march near |
| Onward depth | none | second channel of the same map | same | included | 1 read | always | same | column estimate / map |
| Lightning | emission in the march (M:354) | source list per storm cell | rain channel, clock | under 1 kB | one term per flash in cloud steps, flash frames only | night side | cloud prim | glow sprite in the volume / as here |
| Point and phase curve | none | mean colour against phase | tables | 32 x 8 B | 1 read | under 20 px | all above | as `planet-atmospheres` section 8 |

**No second tree, no separate renderer.** The shell is one primitive in the one march; pages are keyed by body and cell. No hard surface is needed.

**Samples per ray** (counted; only rays that meet the air). A step reads one column; a shadow read is one too. Shadow reads are an upper bound.

| View | Full: steps, in cloud, shadow reads | Cheap: the same |
|---|---|---|
| Globe | 51, 18, 145 | not counted |
| Low orbit, low star | 60, 11, 152 | 46, 6, 30 |
| Hurricane, 900 km | 59, 15, 187 | not counted |
| From a plane | 182, 8, 103 (half size; 242, 15, 181 at full size) | 131, 4, 19 |
| Ground, noon / sunset | 445, 58, 701 / 329, 59, 1066 | not counted |

Counts rise with picture size, because near detail follows the pixel. The table's plane and low-orbit rows are at 800 pixels wide.

**The cheap setting** (`--cheap 1 --q 0.5`): steps twice as long, three to five shadow reads instead of seven to fourteen, and the depth beyond a point read from its column. On one CPU machine, with stored pages, it drew in 23 and 30 s against 143 and 153 s, but those full runs included making the pages, so that ratio is not a fair one. Mean light is **8 % too high from orbit and 13 % too high from the plane**, and it is grainier. The likely cause is that the short shadow march misses cloud; not proven. Correct this before use.

**Estimated GPU time at 3024 x 1890** (DERIVED from the counts; **not measured**). Assumed: 6 filtered texture reads a sample from orbit and 8 near billows, and 30 billion reads a second sustained on an M3 class GPU (PRIOR). It could be wrong by a factor of three either way.

| View | Full, every pixel | Full, one pixel in 16 a frame | Cheap, every pixel | Cheap, one in 16 |
|---|---|---|---|---|
| Low orbit | 240 ms | 15 ms | 87 ms | **5 ms** |
| Plane | 430 ms | 27 ms | 230 ms | **14 ms** |
| Ground, noon | 1700 ms | 110 ms | not counted | not counted |

Reprojection adds about 1 ms (PRIOR). So the cheap setting fits an 8 ms budget from orbit, and does **not** yet fit from inside the cloud layer. What must be cut there is steps through clear air between clouds (over 100 of the 131), by leaping with a finer table of clear blocks, and then shadow reads, with the star depth map above. For scale: a WebGL cloud layer of this family ran at 92-95 frames a second at 4K on an M3 Max with reprojection, and 31 without (READ, first pass).

**Pages.** Now 16 channels. Storms and cumulus placed one by one made them dearer: about 10 to 20 million columns in one to two minutes on four CPU cores. They change only with the weather, so a GPU compute pass can spread them over many frames.

**Twenty planets near.** Only worlds over 20 pixels need weather. Simulate one at a time; the others show the same climate means and column rules without history. Kept per planet after the run: one fine page, 39 MB, or 10 MB at half size. Disk: about 10 MB compressed is a guess.

**Build order**
1. Column pages plus the shell primitive with the air tables, from a stored test page. Largest visible gain.
2. Star depth map and reprojection.
3. Fine page on the GPU from stored history.
4. The climate worker as WASM; check bits against native.
5. Billows near the eye; pages below 100 m.
6. Motion, lightning, the other worlds.

## 7. Target list

| Feature | Shown |
|---|---|
| Comma storms with dry slot, long fronts | yes |
| Open and closed cells, sheets thinning to scattered cells | yes |
| Streets | cold air, and cumulus rows |
| Broken storm belt, separate storms with gaps | yes |
| Anvils leaning downwind, towers through them, long shadows | yes |
| Several kinds at several heights in one view | yes: cumulus, middle deck, anvils, cirrus |
| Hurricane: eye with low cloud, bands, outflow | yes |
| Fields of cumulus on one flat base, many sizes | yes |
| High thin cloud above them | yes |
| Cauliflower against soft ice | yes |
| Dark base, rain curtains | yes |
| Eye with a sloping wall, spokes at the shield edge | yes |
| Closed cells turning to open | yes |
| Silver edges, glory | yes |
| Cloud bow, rainbow | in the light, tested; faint in the pictures |
| Shafts of light | computed; not shown well |
| Red light at the day-night line, blue limb | yes |
| Lee waves | yes, from real ground, section 11.2 |
| Fog in valleys | yes, section 11.3 |
| Lightning, airglow | yes; channels with branches |

## 8. Known faults after the second pass

The list after the third pass is in section 10.

- **No photographs could be opened.** Every photo site is blocked in this environment. The one real picture studied was NASA's cloud mosaic from a public package. Aircraft, ground and probe views were judged against written captions and memory. The brief asked for more.
- Too little fine texture at 40-200 km, and too little cloud at 35-60 N (section 4).
- Venus and Titan have no simulated wind; their patterns are drawn from published descriptions. The placing of Titan's clouds and Venus's Y is OURS.
- The amount of Venus's violet absorber is set by eye. The violet picture has its contrast doubled, the infrared Titan raised eleven times; the captions say so.
- The hot giant's heat view has no gas absorption bands and no scattering.
- Mars craters are shaded by slope only: no cast shadows, no ejecta.
- The truth tracer of `planet-atmospheres` was still not run on these fields.
- The land map is the old one; `planet-land` should replace it.
- Low sun is slow in the reference, up to 14 steps toward the star for every sample, and still too few: shaded cloud edges show golden grain at sunset.
- The cheap setting is 8-13 % too bright (section 6).
- Near clouds have smooth walls with faint curtains; lone towers look like pegs; cumulus from orbit is a little like popcorn.
- The close Earth views were drawn just before round 7, which changes only texels coarser than about 2 km.

## 9. Rounds of the second pass

Small copies in `rounds/` on the images branch.

| Round | Worst faults seen | What was changed |
|---|---|---|
| 1 | texture in blobs; woven streaks; a solid tropical deck | threads along streamlines; storms one by one; streaks only where the wind is strong |
| 2 | cumulus smooth as balloons; speckled decks; small storms like clams | heaps carved from all sides; softer decks; storms scale smoothly |
| 3 | trade cumulus a lace of one size; hurricane veil ended in a circle; levels differed in light by up to 18 % | shower rims; bands shape the veil; a light test for each kind |
| 4 | dark grooves in the ice; tropics veiled | weak storms no longer press the ice down; thinner veil |
| 5 | flat grey cells; ring ripples too regular; Martian dust grey | cells thin toward the rim; ripples halved; dust in its own colour |
| 6 | sheets from orbit still grey, speckled and cut out at full size | sheets are no longer hardened into billows from afar, their tops are domed, and near and far methods change over ray by ray |
| 7 | sheet edges on the globe crumbled like sponge | cells too small for a texel fade through grey instead of being cut |

It got worse once: in round 3 stronger noise made the lace, and that was undone.

**The descent.** `steady.py` compares frames taken straight down, each 1.5 times lower than the last, from 2,600 to 20 km. Best offset is zero pixels in eleven of twelve steps and one pixel in the last, where parallax between heights begins. Brightness changes by at most 2.5 % a step, and the match is 0.96-0.99. `descent.png` shows sixteen frames from 25,000 km to 0.3 km; no jump was seen in them. Frames were drawn from one set of pages; swapping pages while flying was not tested.

**Next pass should try:** real photographs once the network allows; fog, rain curtains and lee waves; more cloud in the northern storm track; the truth tracer on these fields; `planet-land` for the ground; swapping pages during the descent.

## 10. Third pass

**No photograph could be opened again** (review, section 9): the pictures were judged against measured numbers, written descriptions and memory. This is the largest gap in the pass.

### What was built

| Fault given | Cause found in the code | Cure |
|---|---|---|
| Hurricane: equal white grains | centres of closed cells drawn over warm sea; cumulus of a few fixed sizes | cells only where a sheet exists; every size within a family; rows along the storm's own wind |
| Hurricane: flat white plate | light treated every cloud top as level | pages store the slope of the top, and light meets the tilted face |
| Hurricane: ragged hole of an eye | a threshold on noise | `cyclone.rs`: a bowl whose wall climbs outward at 35 degrees from level (tested), scalloped rim, low cloud turning on the floor, overshooting tops, fibres 10-20 km apart leaving the shield, bands at some 15 degrees, cells large inside and small outside |
| Cells like torn paper | one brightness, one height, cut by noise | water grows as the square of height; three sizes of lump; the pattern turns inside out from closed to open |
| Square cloud bases, straight steps | thin skirts of a second density round each heap; nothing moved sideways at the base | one density per heap; drawn in under the shoulder, ragged by about 50 m, thinning over 160 m |
| Checkered high sheet | "streaks" were averages of points a whole wavelength apart | noise stretched along the wind from a lattice of anchors (tested: alike 6 km along, unlike 6 km across); trails that follow falling crystals |
| Light | one phase function for all colours; no rain | phase tables by wavelength for drops of 9 um and rain of 180 um |
| Storm from the side | a stack of columns | clusters, flanking line, carved turrets, thick windward anvil, rain, lightning channels with branches |
| Motion | texture stood still while clouds drifted; heaps only faded over six hours | texture carried by the wind and rising 1 m/s; each heap has its own life; hurricane cells ride on turning rings, so shear never smears them |

EXACT: drop phase functions (Lorentz-Mie), the turning of the rings, the star depth in the limit of small cells. APPROXIMATE: everything else. OURS: band shape, cell sizes by radius, lives of heaps, overshoot heights, rain shaft shape, all lightning geometry.

Bows and glory (tested, `test_light.py`): rainbow at 40.0 degrees in violet and 42.0 in red from the point opposite the Sun (known: 40.5 and 42.4); cloud bow at 38; glory ring 1.3 degrees in blue and 2.1 in red.

### Speed: where it goes, and what was cut

Counted, not timed on a graphics card. A step reads one column; a shadow read is one more. Rays that meet the air only.

**1. Shadow reads** were the largest item in cloud. `sunvol.rs` stores depth toward the star on a block over each page, filled from the top down with one or two reads a point; a sample then marches four short steps and reads the rest.
**2. Steps through clear air** were the largest item near the ground: 234 steps, 3 in cloud. The table of clear blocks merged all layers, so nothing between cumulus and cirrus could be leapt. It now keeps four layers at three block sizes: 133 steps at the same error.

Error against cost, 1 sample a pixel, against twice the steps, every shadow marched and 6 samples. Error is the root mean square of exposed brightness, white being 100 %, over blocks of 4 x 4 pixels, so that grain counts little. "Small block" has 8 to 10 times fewer points.

| Steps (`--q`) | Orbit, marched: reads, error | Orbit, stored | Orbit, small block | Ground, marched | Ground, stored | Ground, small block |
|---|---|---|---|---|---|---|
| 0.35 | 123, 0.82 % | 44, 1.27 % | 44, 1.83 % | 97, 1.32 % | 83, 1.65 % | 83, 1.68 % |
| 0.5 | 157, 0.73 | **50, 1.18** | 50, 1.76 | 119, 0.92 | **101, 1.31** | 101, 1.36 |
| 0.7 | 204, 0.69 | 57, 1.16 | 57, 1.74 | 140, 0.59 | 119, 1.01 | 119, 1.08 |
| 1 | 273, 0.68 | 67, 1.14 | 68, 1.73 | 173, 0.42 | 144, 0.91 | 144, 0.99 |
| 1.5 | 390, 0.67 | 85, 1.15 | 86, 1.73 | 223, 0.29 | 182, 0.81 | 182, 0.92 |

- Below 0.5 the error climbs; above it, more steps from orbit buy nothing. **Default: 0.5 with the stored block.** Reference: 1.5 or more, marched. Cheap: 0.35 with the small block.
- Bias is 0.2 to 0.6 % too dark with the block (up to 1.0 % with the small one). It replaces the old `--cheap`, which was 8 to 13 % too bright.
- Pictures were 320 and 256 pixels wide. The ground view holds little cloud, so its shadow cost, and the block's gain, are understated.

At full picture size, `--q` 1 unless said:

| View | Steps | In cloud | Shadow reads | Second pass, all reads |
|---|---|---|---|---|
| Globe (marched: no block) | 52 | 20 | 153 | 196 |
| Hurricane, 900 km | 58 | 12 | 23 | 246 (59 + 187) |
| Eye, 400 km | 44 | 14 | 22 | - |
| Cells | 42 | 5 | 9 | - |
| Low orbit, Sun 8 degrees up | 58 | 10 | 18 | 212 (800 wide) |
| From an aircraft | 133 | 16 | 60 | 423 |
| Ground, noon | 233 | 103 | 411 | 1146 |
| Ground, against the Sun, with shafts | 267 | 130 | 518 | - |
| Thunderstorm, side, 0.7 | 223 | 86 | 334 | - |

**Estimated time at 3024 x 1890** (DERIVED; assumptions of section 6, which could be wrong by three either way; **not measured**). Orbit at 0.5 with the block, at full size: about 60 reads x 6 texture reads x 5.7 million pixels is 68 ms, or **about 4 ms** at one pixel in 16 a frame. From an aircraft, about 135 reads at 0.5 (scaled from the counts above): **13 ms** if every step costs a full column, **about 5 ms** if a step in clear air reads only the small table, as it should. Rebuilding pixels from the last frame adds about 1 ms (PRIOR), refreshing the block about 0.2 ms if a sixteenth is renewed each frame. So orbit is just above the 3 to 4 ms goal, and the aircraft view misses it even on the kinder count. **Close to a thunderstorm, and from the ground under a sheet of high cloud, it is several times over**: 86 to 130 steps in cloud and 330 to 520 shadow reads. Thin ice is the reason on the ground: it is walked twice, with short steps, and never grows dark enough to stop the ray. Cut that first.

What it holds: pages have 23 channels now (16 before), about 190 MB for four pages of 1024^2 at 16 bits, too much; slopes, rain and tower depth pack into 8 bits, about 110 MB. Star depth, 512^2 x 40 at 8 bits: 10 MB a block.

### New rows for "What we must build"

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Star depth block | `sunvol.rs` | compute pass, one level a dispatch, top down | pages, star | 10 MB a block, two blocks | 1-2 reads a point | under 3000 km | pages | 300^2 x 20 / 700^2 x 40 |
| Clear table | `clouds.rs: bound` | compute pass; three levels, four layers | pages | under 2 MB a page | one pass over the page | always | pages | one level / three |
| Top slopes | `clouds.rs: slopes` | same pass | pages | 4 bytes a texel | 5 reads a texel | orbit | pages | - |
| Storm core | `cyclone.rs` | WGSL port | storm list | none | about 80 noise reads a texel in the storm only | any | fine page | fewer cell sizes |
| Drop colours | `export_air.py: drops` | texture 233 x 10 x 2 | drop size | 9 kB at 16 bits | 1 read a ray | under 100 km | - | - |
| Rain | `clouds.rs: rain` | in the march | page channel | in page | 1-4 noise reads a step below a storm | under 300 km | pages | no texture / as here |
| Lightning channel | `render.rs: channel` | line list with glow | storm seed, clock | 20 kB a flash | tested per pixel here; draw as lines | night | rain channel | - |

### Tests

`cargo test --release`: 18 tests, about 6 seconds. New: eye is a bowl; the storm keeps ordinary weather out of its core and lets it back without an edge; a minute of hurricane changes no more than 6 % of its light; streaks follow the wind; stored star depth against a fine march; cumulus change by less than 8 % in 15 s; light kept for a breaking sheet. `python3 test_light.py`: bows and glory.
Light is kept between texels of 1.5, 6 and 24 km within 13 % for storms and for a breaking sheet, and 6 % or better for the other four. The storm case is **looser than the second pass (7 %)**, because towers now fade out before they become white specks.
Three of these tests found real faults: cumulus vanished in dead calm, the storm cleared the weather outside itself instead of inside, and light drifted between levels.

### Rounds

| Round | Worst faults seen | What was changed |
|---|---|---|
| 1 | cells smooth balls; shield flat; page edge | clumps; slopes of the top |
| 2 | net of open cells over the tropics, like lace; bubbles for overshooting tops | open cells only in thin cool sheets; ragged edges |
| 3 | cells flat grey pads with grain | lumps, water by height, exact depth within a sheet |
| 4 | shadow cost; pencil towers; net of slivers on the anvil | star depth block; height tied to width; thin ice reads only thin ice |
| 5 | anvil hollow at its windward rim; no colours opposite the Sun | thick rim; phase by wavelength |
| 6 | low orbit got worse: anvils like plaster | pouches no longer shift the lit face; fibres; exact depth in ice |
| 7 | even flakes round the hurricane | they were cells, not cumulus: gated by the sheet |
| 8 | an arc of bare sea round the storm | weights were upside down |
| 9 | white specks, then beads, on the globe; tower walls like poured plaster | towers and cells keep an even tone until a texel can show them; billows bite deeper |

It got worse twice, in rounds 2 and 6, and both were undone.

### What still gives it away

1. **Nobody has held it beside a photograph.** This comes first for the next pass.
2. The eye's wall is too smooth: no curved grooves, no steps.
3. Some anvils from low orbit have bright raised rims, like a pie. Real ones thin away.
4. Towers in the far distance are smooth pegs, where the near page ends and the coarse one takes over.
5. The shaded side of a tower is one flat blue-grey: light from sky and neighbours is a single number.
6. Thunderstorm bases are low and flat; no shelf, no wall cloud, pouches under the anvil barely seen.
7. The rainbow is there but faint, seen in one patch of rain, and that view has boxy gaps between towers. The glory lacks its outer rings.
8. Shafts of light are computed, but no picture shows them well: the haze is even, and the broken cloud found so far stands too far away.
9. Lightning lights cloud as if from a lamp: no light through many scatterings, and the sea is not lit by it.
10. Heaps close overhead have pale, see-through rims, and high cloud from the ground has a few upright tears where its height jumps. Lumps on closed cells are too alike from one cell to the next.
11. Sea has no waves near the camera (`planet-ocean`), which makes ground views look unfinished.
12. The clips are drawn at 12 frames a second and doubled by following motion; grain is visible.

**Next pass should try:** photographs; light from the sky by direction (a small table of sky brightness above each column); towers carved in the coarse page too; a shelf and wall cloud; shafts under a cumulus field with uneven haze; a WGSL port of the pages, the clear table and the star block, to replace the estimated times with measured ones.

## 11. Fourth pass: shape, placement, motion, fog

Light inside clouds belongs to `cloud/sky-light`. Late in this pass it pushed a light grid that is plainly better: the shaded side of a tower is modelled, with colour from sky, sea and neighbours, where ours is one flat blue-grey. **It is merged here** (commit 79b68e4b, unfinished: its document still has gaps), with three one-line changes so that it builds with the newest shapes; its 10 tests pass on them. It draws these clouds, fog and ground through its own viewer (`sky-light pic`), and `storm-sky-light`, `field-sky-light` and `valley-fog-sky-light` show the two jobs together. **All other pictures of this pass still use the older light of `render.rs`**, since the grid is not yet built into that march, which owns the pages, orbit views and the storms of the simulated weather. That is the first thing to do next.

### 11.1 Compared with real pictures, for the first time

NOAA's store of GOES-16 data was open. Six windows at 0.5 km a pixel were read and set beside our maps at the same scale and grey law (review, section 10). Contrast of a closed sheet by size (spread of log brightness between blurs, MEASURED on both):

| Width of the parts, km | 1.6 | 3 | 6.5 | 13 | 26 | 50 | mean reflectance |
|---|---|---|---|---|---|---|---|
| GOES-16, off Chile, 17 Oct 2020 | .037 | .048 | .065 | .090 | .106 | .117 | .40 |
| Ours, at first this pass | .081 | .101 | .117 | .118 | .097 | .073 | .41 |
| Ours now | .046 | .069 | .089 | .102 | .105 | .102 | .39 |

So the sheet agrees within 15 % from 13 to 50 km and is still a third too rough below 7 km. The grey law of our map is a rule of thumb, not the full light model. **Still not compared:** ground and aircraft photographs. Every such site was refused again.

### 11.2 What was built

| Fault given | Cause found | Cure | Where |
|---|---|---|---|
| Storm: squat block, lumps of one size, flat cut base | a storm was a set of columns | **grown from thermals**: bubbles that leave the ground in turn, widen by .15 to .20 of their rise, leave a stem, roll their lobes outward and down, throw lobes in three generations, dry from the rim. Written into voxels as distance and dryness; finer lobes come from the billow block | `grow.rs` |
| Anvil: smeared slab, no fibres, no spreading upwind | a stretched ellipse | **outflow in a steady wind**, a source in a stream: outline and streamlines in closed form. Blunt upwind edge, fan, fibres that lie on streamlines, pouches, rings round the dome | `anvil.rs` |
| Anvil: curtains | columns pulled straight up | thick ice is read at places moved by billows, differently at each height | `clouds.rs: pages_at` |
| Rain view: boxes, blank walls, blue patch | the same columns | grown towers; rain fades in without a threshold; a rainbow's foot now stands in it | same |
| Night storm: white lamp, cut edge | flash light ignored the cloud in its way | five steps toward the flash; what is stopped seeps on as 1 / depth (OURS) | `render.rs` |
| Cells: equal grey flakes | cells were cut out of clear sea | one layer; nested domes 64 to 0.15 km that bend one another; creases open only where the whole layer thins, or in pockets | `clouds.rs: column` |
| Trade cumulus spread evenly | probability too smooth | clumps and arcs 40-200 km across; small ones everywhere, large ones only inside | same |
| Globe: torn edges | cells cut holes at every size | sheets thin over hundreds of km along the threads of the wind | same |
| Glory over a blank sheet | no relief below 700 m | rolling tops a tenth as high as wide | same |
| Upright tears where a deck's height jumps (third pass, no. 10) | filtering mixed heights of cloud and of clear texels | clear texels take over their neighbours' heights | `Page::spread` |
| Lee waves, lens, cap and banner cloud | needed real ground | waves summed from every slope upwind, one trapped mode of length 2 pi U / N; plates where crests pass saturation; cloud where a slope lifts air to its base | `relief.rs`, `column` |
| Missing kinds | - | fallstreak holes with their feather, virga under middle cloud, roll clouds | `column`, `pages_at` |

EXACT: outline and streamlines of the anvil (tested: stops at 9.00 km for 9, reaches 26.7 km to each side for 26.7), one wave mode over low hills, distances that rays leap by (never too long, tested). APPROXIMATE: all else. OURS: number and timing of thermals, sizes of lobes, thinning of ice, shelf and wall cloud, moisture for the wave pictures (set by hand to .9, the weather there was dry).

**Placement stays with the weather.** The same seeds that place a cloud on a page are collected and grown; those clouds are then left out of the page. A cloud is therefore the same one from orbit and from beside it. Only its fine shape changes hands; near the edge of the voxel block this could show. Clip `down` keeps one block for the whole flight, so nothing is swapped there.

**Real ground.** `relief.ts` reads a square of the planet's own height map, 100 m a texel. That map has hills but no valleys, so `relief.rs` lets rivers cut it (stream power law, priority flood). `planet-land` owns the final land; its pages should replace this.

### 11.3 Fog

**Yes: it varies along the ground as well as with height.** Fog is a thin layer of cold, heavy, wet air that flows like slow water (shallow water with the weight of its own excess density, wind above, drag below). One solver makes four kinds:

| Kind | What the solver is told | What comes out by itself |
|---|---|---|
| Valley fog | every clear hour of night makes some 5 to 14 m of cold air everywhere | it drains, joins, fills hollows with a level top, leaves ridges bare |
| Ground mist | the same, young | a few metres in the dips between low hills |
| Sea fog | a layer stands ready over cold sea; wind; warm ground eats it | it presses on the coast, enters gaps, spills over saddles |
| Fog over a ridge | the same, deeper | clip `pour` |

Two more need no flow: **steam** over warm water (closed form: cells drawn along the wind, height by temperature difference) and **hill fog**, which is cloud meeting the slope.

The solver leaves four numbers a cell: depth, two speeds, height of the surface. The fog keeps its level surface and takes its depth from the true ground below, so spurs stand out and gullies fill. Texture rides on the solved flow, tops tear, edges fray. After sunrise the base lifts, the top is eaten and holes grow (`day=` hours). It has its own map of depth toward the star, with levels that follow the ground, and one map of the height of the hills' shadow, which also shades air and cloud.

Fields are the same at every distance. It was drawn from inside, from a hill, from the air. **From orbit it is only drawn inside a solved patch;** there is no fog in the global weather pages yet.

Tested: 6 hours of night put 204 m of cold air on a valley floor and 16 m on the ridge, where 84 m were made everywhere; it drains downhill; sea fog 250 m deep passes a gap and not a 600 m wall; same bits for one and four threads.

### 11.4 What we must build: new rows

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Grown clouds | `grow.rs` | compute pass: puffs, splat, distance sweep (jump flood) | cloud seeds from the page pass, clock | 2 numbers of 8 bits: 520 x 520 x 81 = 44 MB; 300 x 300 x 50 = 9 MB | about 0.1 s on four CPU cores for 110 clouds or one storm, with 8,000 to 10,000 puffs, in the first version; with the sweep and three times the lobes 1 to 2.5 s, most of it the sweep on one core; one read and up to 7 block reads a sample | under 40 km; a storm under 80 km | pages | small block, two generations / as here |
| Anvil | `anvil.rs`, WGSL | - | storm seed, winds | none | 10 to 20 noise reads a texel near a storm | any | pages | - |
| Fog flow | `fog.rs` | WASM worker | ground, wind, hours of night | 4 x 16 bits x 450^2 = 1.6 MB; star map 9 levels at 8 bits, 1.8 MB | 450^2 cells, 8 h of night: 7 s on four CPU cores; at 225^2: 2 s | under 100 km | land pages | 225^2 / 900^2 |
| Fog in the march | `fog.rs: ext, stride` | WGSL | same | - | 2 reads of maps and 2 to 14 of the block a sample | same | - | 3 sizes of texture / as here |
| Hill shadow | `relief.rs: cast` | compute pass | land, star | 2 bytes a texel | one march a texel when the star moves | any ground view | land pages | - |
| Lee waves | `relief.rs: wave` | worker | land, wind | 3 x 8 bits, coarse | about 250 reads a coarse cell | under 500 km | land pages | - |
| Page pass, clear table, star depth | **WGSL, tested** | dispatch in the engine | - | below | below | - | - | - |

### 11.5 Speed

**Reads per ray.** Now: grown clouds are leapt by true distance; thin ice is walked once, by its own depth, and shaded from its column; two star reads instead of four once deep in cloud; rays stop when one part in 67 of the slowest-fading light is left, not one in 245.

At full picture size (1600 wide, `--q .6`). The third pass was counted at `--q 1` (storm .7), so part of each gain is the setting:

| View | Steps | In cloud | Shadow reads | All reads | Third pass, all reads |
|---|---|---|---|---|---|
| Low orbit, Sun 8 degrees up | 45 | 6 | 5 | **50** | 76 |
| Cells from orbit | 37 | 4 | 5 | 42 | 51 |
| From an aircraft | 110 | 7 | 23 | **133** | 193 |
| Trade cumulus, low | 100 | 9 | 26 | 126 | - |
| Ground, noon, high cloud | 262 | 76 | 90 | **352** | 644 |
| Thunderstorm, side | 177 | 50 | 119 | **296** | 557 |
| Thunderstorm, 10 km | 201 | 47 | 95 | 296 | - |
| Sea fog on a coast | 87 | 24 | 78 | 165 | - |
| Valley fog, low star | 83 | 25 | 245 | 328 | - |
| Inside fog | 81 | 42 | 110 | 191 | - |
| Globe | 45 | 12 | 101 | 146 | 205 |

A sample in a grown cloud costs one voxel read and up to seven of the billow block. A step in fog also reads ground and fog maps.

Error against cost, against 1.6 times the reference's steps, four samples a pixel, old march, no short cuts. Pictures 288 wide. Error: root mean square of exposed brightness in blocks of 4 x 4 pixels, white is 100 %. Measured before the leap by true distance, which cut steps further without touching what is sampled.

| `--q` | Ground, noon: old reads, error | lean | Aircraft: old | lean | Valley fog: old | lean |
|---|---|---|---|---|---|---|
| .35 | 139, 1.79 % | 119, 1.73 | 82, 1.61 | 79, 1.63 | 116, 2.24 | 94, 2.82 |
| **.5** | 183, 1.14 | **155, 1.21** | 90, 1.22 | **86, 1.21** | 120, 1.62 | 101, 2.18 |
| .7 | 241, .77 | 203, .93 | 100, .93 | - | 136, 1.25 | - |
| 1 | 329, .56 | 270, .77 | - , .65 | - , .65 | - , 1.10 | 157, 1.64 |

The fog view lost accuracy in the thin ice round a low star. The lean rule is now off within 37 degrees of the star; that column was not measured again.

**Estimated, not measured on a graphics card** (assumptions of section 6, wrong by up to three either way): low orbit 50 reads x 6 texture reads x 5.7 million pixels is 57 ms, **about 3.6 ms** at one pixel in 16 a frame. From an aircraft, 30 reads in or for cloud at 8 texture reads and 103 clear steps at one is 65 ms, **about 4 ms**; if every clear step cost a full column, 13 ms. By the same rule a thunderstorm close by is 10 to 14 ms and valley fog against the Sun 15 ms or more: **both miss the budget.** Rebuilding pixels from the last frame adds about 1 ms (PRIOR).

**Page memory: 100 MB** for four pages of 1024^2, against 190. A texel is 24 bytes: one rgba16float and four rgba8unorm, all formats every WebGPU device can filter. Extinctions are stored as dithered fourth roots: square roots left thin ice only a few shades, seen as contours on Mars. Loss MEASURED on whole pictures: 0.57 % from an aircraft, 0.22 % over cells from orbit, 0.46 % over Mars. All pictures of this pass were drawn from packed pages.

**WGSL.** `wgsl/column.wgsl` (page pass) and `wgsl/shadow.wgsl` (clear table, star depth) use only core WGSL: 32-bit floats, storage buffers, no optional features. `wgsl/match.mjs` runs them in Chromium's software WebGPU and holds them against the Rust code for stratocumulus, trade cumulus, storms and a front. Mean light of a column differs by at most .0003 (of .05 to .43); under 0.1 % of texels differ by more than .02; the clear table is equal to the last bit printed; light toward the star differs by at most .0004 on average, .026 at worst. A wrong constant put in on purpose makes it fail. **Not in WGSL:** hurricanes, hill clouds, other worlds, billows near the eye in the star block (so blocks with cells under a km differ), slopes, spreading of heights, packing, grown clouds, fog. Texels under 50 m would need an origin of their own, as floats run out.

### Clips

| Clip | What | Notes |
|---|---|---|
| `grow` | ten minutes of one cumulus in ten seconds | 40 frames drawn, the rest filled in by following motion; that cloud is placed by hand (`--hero`), its neighbours by the weather |
| `pour` | a deep layer of sea fog comes over a ridge, 24 minutes in ten seconds | 60 frames drawn; the flow is solved again for every frame |
| `down` | 25,000 km to 60 m above the sea | 96 frames, one set of pages and voxels throughout, so nothing is swapped |

Continuity of `down`, MEASURED on small grey copies: the change from frame to frame is even (1 to 28 of 255) but for one frame, 55. That is the 0.3 km deck of middle cloud at 6.6 km, entered and left within two frames because the eye falls 1.2 km a frame there. It is a real crossing and no fault of the levels, but it reads as a blink; the flight should slow down there.

### 11.6 Rounds

| Round | Worst faults seen | What was changed |
|---|---|---|
| 1 | storm a stack of blocks; ground without valleys; fog missed by the leaps, full of grain | thermals in voxels; rivers; fog asked before leaping, steps by its own depth |
| 2 | tower stood apart from its anvil; curtains in the ice; closed cells as floes | anvil as outflow; ice bulges; one creased sheet, weights set by GOES-16 |
| 3 | fog in threads and cottage cheese; white caps of fog on spurs; waves from the rim of the patch | texture on a fixed lattice; level surface over true ground; hill waves without a rim |
| 4 | globe one even crumb; cumulus lost half their light at coarse texels; lamp in the night storm; blank glory | sheets thin along the wind; light tests set again; flash through cloud; rolling tops |
| 5 | slit in the anvil upwind; leaps into cloud; thin ice skipped; specks on fog | first two found by the new tests, not by eye: limit of the outline, true distances; shorter steps in ice and under the fog's lid |
| 6 | anvils from orbit like cobbles; cumulus like smooth balls; middle cloud all grain | bulging of ice only near the eye; 32 lobes a puff, not 15; water as thick as lifted air holds (65 a km at 300 m; it was 18); decks of drops entered with short steps |

It got worse three times: anvils from low orbit (round 5, mended in 6), the first creased sheet was all fine contrast (round 2), and the first repaired fog texture was as lumpy as cumulus (round 3). All were set back by measurement or by eye. The cobbles were missed at first because the preview was half size and hid them.

### 11.7 Tests

`cargo test --release`: 25 tests, about 7 seconds alone on four cores. New: outline of the anvil; cold air pools; sea fog takes the gap; carved ground has few hollows and is hit where a fine search hits it (32 m at worst, on 150 m cells); grown clouds have a flat base and safe leaps; no hills, no waves. `node wgsl/match.mjs PROGRAM WEATHER LAND.f32`: shaders against Rust.
Light kept between texels of 1.5, 6 and 24 km: 14 % at worst for a breaking sheet, 9 % for cumulus, 8 % for storms, 7 % or less for the rest (MEASURED).

### 11.8 What still gives it away

1. **No ground or aircraft photograph has been held beside these.** Only satellite pictures could be opened.
2. The globe: edges of sheets are still a little torn, and fronts lack the long smooth veils of real ones. The hurricane still looks like a small bright sticker; `cyclone.rs` was not touched.
3. Shade inside storms is one flat blue-grey in all pictures but the three drawn with the light of `cloud/sky-light`, which cures it; its viewer still shows less of our fine lobes. One limit was mended here: thin cloud that absorbs nothing must show the brightness around it, and our sky term gave .65 of it.
4. The anvil seen from the side: its plume downwind is a soft band; pouches hardly show; beside the core a smooth lobe of page ice stands behind the grown, knuckled part.
5. The cumulus of the clip grows top-heavy, like a mushroom: its later thermals widen too much for the stem they leave.
6. Shelf and wall cloud are in the shape but do not read as such in any picture. The plume above the anvil is not drawn.
7. Closed sheets are a third too rough below 7 km, and some borders between open and closed patterns are too sharp.
8. Lens clouds have a slightly saw-toothed rim, and their moisture was set by hand.
9. Fog: ground under it is bare and even, with no trees standing out; there is none in the global pages; ground mist is a faint streak; the river-cut land has too even a spacing of valleys.
10. Wisps passing the eye inside fog are faint at this strength of fog.
11. Grown clouds carry over to page clouds at the edge of their block without a blend; a camera that flies far needs blocks that follow it. Not tested.
12. Night storm: the rain lit by the flash is a bright strip at the horizon with square ends, and a few far heaps beside it are still boxes.
13. Roll clouds, fallstreak holes, virga and billows are in the field, but no picture was found or made that shows them.
14. Venus and Titan still have no simulated weather.
15. All times are estimates from counts. No graphics card has run this.

**Next pass should try:** building the light grid of `cloud/sky-light` into `render.rs`; the hurricane and fronts on the globe; blending voxel blocks into pages in flight; fog in the global pages by valley share and humidity; steps close to storms (nearest: half-size rays inside thick cloud); a jump-flood distance pass and the voxel splat in WGSL.
