# Planet clouds and weather

23 Dec 2026. Sources: `cloud-rendering-review.md`. Code: `photoreal/tools/objects/planet-clouds/`. Pictures: branch `cloud/planet-clouds-images`. Labels as in `COMMON.md`; OURS marks a choice of our own.

## 1. In short

Noise does not decide the weather here. A small simulation does.

1. **Simulate** the moving, wet air of the planet on a coarse grid, from its record, land map and seed.
2. **Sharpen** it by following the air backward from every fine point. Fronts, comma storms and dry slots appear by themselves.
3. **Turn each column of weather into three cloud layers** with the pattern that kind of air makes, and store them on nested pages.
4. **March air and cloud together**, ten wavelengths at once, from orbit to standing height, with one field.
5. Near the eye, mean density becomes **solid billows** that fill the same share of space.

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

**Hurricanes** are smaller than the grid. They are placed where the simulated state allows: warm sea, moist middle air, little shear, 13 to 26 degrees from the equator. A Holland vortex is added to the wind, so nearby air winds in. The cloud of the core is drawn by rule. The best three places are taken, so there are always three: a simplification.

## 4. From weather to cloud (`clouds.rs`)

| Kind | Cause in the page | Pattern |
|---|---|---|
| Closed cells | strong inversion, sinking dry air above, sea | cells of 26 km, thin lines between |
| Open cells | cold air over warm water with wind | cells to 38 km, cloud on the walls |
| Trade cumulus | warm sea, otherwise clear | clusters, in lines along winds above 6 m/s |
| Fronts, storms | condensation along the path, moist middle air | sheets drawn out by the wind; top from the level of the water |
| Towers, anvils | water and rain over warm ground | clusters 40-330 km, lumps of 17 km, ice spread with fibres along the high wind |
| Cirrus | moist high air | streaks along the wind, four to five times as long as wide, at every size |
| Polar cloud | moist, cold, near the ground | even sheet |

- **Thickness is spread widely**, as in nature: the median cloud has an optical depth near 7, towers above 200.
- **Light is kept between levels.** Texture too fine for a texel is not dropped: its variance is known and enters as a softer edge, and broken cloud is stored as the even depth that sends back the same light. Mean cloud albedo at 1.5, 6 and 24 km texels agrees within 7 % (test).
- **Solid billows.** Within about 100 km the mean density k becomes cloud of a natural density in a share of the space, chosen by billow noise. The mean stays roughly, the edge turns hard. The curve used is steeper than the exact one, so near towers hold somewhat more water. APPROXIMATE.
- **Motion.** Every pattern is born each half life, drifts with the wind for one life (24 h large, 3 h small) and is weighted by sin(pi age / life). Two are alive at once and their squared weights sum to one, so cover does not pulse and shear cannot grow without end. The stills are the moment when one stands alone.

## 5. Light (`render.rs`)

- Air: tables solved by `planet-atmospheres/cheap.py`. All orders of scattering.
- Cloud: the same job's three-part source, fitted to path tracing (17 % direction error, 5 % flux on slabs). Its two depths, toward the star and onward, are marched through the same field. Thin decks far away are integrated in closed form instead: sampling them made speckle and lost light.
- Sun colour through the air is read at every height, so cloud tops turn red at the day-night line with nothing added.
- Sky light and sea light on cloud are cruder: -19 to +13 % in that job's tests.
- Under cloud, ground keeps a diffuse share 1 / (1 + 0.1 tau mu).
- Lightning: point sources of about 0.7 to 7 MJ of visible light within a one-second frame (PRIOR range 0.1-10 MJ), thinned by a decay in distance. The spread law is OURS and unchecked.
- **Camera:** white balance on the planet's own star, 3.5 % of light in lens and eye glare, exposure, a film curve. Stars are at true brightness, so they vanish beside a sunlit planet, as in real photographs.

**Brightness near full phase** (DERIVED, colour bands of linear sRGB, against DSCOVR EPIC's 0.28 at 443 nm and 0.22 at 680 nm, ABSTRACT): see section 9. The brief's 0.43 is a value extrapolated to exact full phase (PRIOR); a spacecraft that sees Earth almost full measures much less. We compare with the measurement.

## 6. What we must build

Paths under `photoreal/src/`. M is `shaders/photometric/dust-volume-march.wgsl`.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Climate worker | `gcm.rs` here, native | WASM build; stage in the worker of `planet-kinds` | record, land map, seed | 6 fields x 9 levels x 18k columns x 17 times: 34 MB at 16 bits while working, dropped after | about 14 s a simulated day on one core (measured on a shared 2.1 GHz server, so rough), so about 6 minutes for a cold start of 26 days | planet over 20 px | land maps | 128 x 64, about a third of the time / 192 x 96, kept running |
| Fine page | `weather.rs` | GPU compute version | history | 1024 x 512 x 16 channels x 16 bits = 16 MB | 4 levels x 24 steps x 192-384 history reads a texel; about 30 CPU seconds here at 1024 x 512 | over 20 px | climate | recompute a sixteenth a frame / only the seen side |
| Column pages | `clouds.rs: column` | compute pass; page cache | fine page, land, seed, clock | 12 channels x 16 bits; four pages of 1024^2 = 100 MB; 10 channels at 8-16 bits about 60 MB | 60 to 200 noise reads a texel, once per texel and per minute of weather | over 20 px; finer pages under 1000 km | fine page | two pages / four, blended at the edges |
| Cloud primitive | march of prims (`shaders/photometric/volume/vt-sample.wgsl:678`), kinds 1-4 (`photometric/volume/layout.ts:62`) | a kind SKY: a shell whose density is read from pages | pages | 1 prim | see below | over 1 px | AIR prim of `planet-atmospheres` | fewer steps, reprojected / full |
| Billow block | none | one repeating 128^3 texture, 4 channels at 8 bits | fixed seed | 8 MB | up to 6 reads a sample within 100 km | under 100 km | - | 3 octaves / 6 |
| Star depth | light groups and shadow bricks (`vt-sample.wgsl:338, 350`) | a depth map toward the star for the seen area, two channels: distance and depth | star direction | 4 x 512^2 x 4 B = 4 MB | replaces most shadow reads | always | cloud prim | map only / map far, short march near |
| Onward depth | none | second channel of the same map | same | included | 1 read | always | same | column estimate / map |
| Lightning | emission in the march (M:354) | source list per storm cell | rain channel, clock | under 1 kB | one term per flash in cloud steps, flash frames only | night side | cloud prim | glow sprite in the volume / as here |
| Point and phase curve | none | mean colour against phase | tables | 32 x 8 B | 1 read | under 20 px | all above | as `planet-atmospheres` section 8 |

**No second tree, no separate renderer.** The shell is one primitive in the one march; pages are keyed by body and cell. No hard surface is needed.

**Steps per ray in the reference** (counted at full picture size, only rays that meet the air; not timed)

| View | Steps | In cloud | Shadow reads, upper bound |
|---|---|---|---|
| Globe | 41 | 12 | 100 |
| Hurricane, 900 km | 45 | 10 | 132 |
| Low orbit, low star | 52 | 8 | 116 |
| From a plane | 284 | 45 | 548 |
| Ground, noon / under a storm / sunset | 263 / 122 / 259 | 8 / 24 / 8 | 93 / 286 / 294 |

A coarse table of lowest base and highest top per 16 x 16 texels lets rays leap over clear air. In one small test it cut steps from 356 to 75 with the same mean light (0.3 % apart).

At 3024 x 1890 (5.7 million pixels) that is 0.8 billion field reads for the globe and up to 4.7 billion from a plane: far too many for 60 frames a second. Needed: star depth from a map (removes most shadow reads), one pixel in 16 marched a frame with reprojection, and one march shared with the galaxy. That leaves about 15 to 100 million steps a frame, each one page read and, near the eye, up to 6 billow reads. This is a count, not a promise. For scale: a WebGL cloud layer of this family ran at 92-95 frames a second at 4K on an M3 Max with reprojection, and 31 without (READ).

**Twenty planets near.** Only worlds over 20 pixels need weather. Simulate one at a time; the others show the same climate means and column rules without history. Kept per planet after the run: one fine page, 16 MB, or 4 MB at half size. Disk: about 10 MB compressed is a guess.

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
| Open and closed cells, streets | yes; cells too even in size |
| Tropical clusters, anvils with fibres | yes; anvil edges sometimes blunt |
| Hurricane: eye, bands, outflow | yes; the eye is too round, no low cloud inside |
| Thin cloud commoner than thick | yes |
| Cauliflower against soft ice | yes |
| Dark flat base | in part; bases are flat but light, no rain curtains |
| Silver lining | seen toward a low star |
| Shadows on sea and lower cloud | yes, best in low light |
| Red light at the day-night line | yes |
| Blue limb thickening | yes; thin brown layer not seen |
| Wave clouds behind mountains, fog in valleys | **no** |
| Lightning | yes, simple |
| Cloud held by coasts and ranges | only as far as the coarse grid sees them |

## 8. Known faults

- Venus, Titan: no simulated wind. The hot giant and Mars have no comparison with data beyond the eye.
- The truth tracer of `planet-atmospheres` was not run on these cloud fields; the light is checked only on slabs and its own three scenes.
- Real photographs could not be opened in this session, so rounds were judged against described features and memory.
- The land map has blocky dry and wet zones; `planet-land` is new and should replace it.
- No plants, waves or craters: owned by other jobs.

## 9. Results and rounds

**Brightness with the star 8 degrees from behind the camera** (DERIVED; linear sRGB bands, so only near the instrument's)

| Face of the planet | Red | Green | Blue |
|---|---|---|---|
| 118 W | .215 | .236 | .290 |
| 0 | .185 | .211 | .273 |
| 120 E | .181 | .196 | .248 |
| **Mean** | **.19** | **.21** | **.27** |
| DSCOVR EPIC daily mean (ABSTRACT) | .22 at 680 nm | - | .28 at 443 nm |

Blue is right, red about 12 % low. The first globe of `planet-atmospheres` gave 0.18.

**Cover by latitude** (one moment; Earth column PRIOR): 0.49-0.54 at 20-30 N (Earth .42-.48), 0.65-0.70 at 0-10 N (.50-.53), 0.72-0.80 at 50-60 N (.74-.79), 0.63-0.73 at 20-30 S (.42-.48), 0.79-0.83 at 50-60 S (.74-.79). The southern dry belt is too cloudy.

**Tests** (`cargo test --release`, seconds): own functions against the library; noise variance; variance left out; soft edge against its integral; air mass and wind range; same bits on one and four threads; light kept across texel sizes. The noise test caught an error of ours: the spread was 0.67, not 1 as claimed. The statement was corrected and the pictures kept.

**Motion, measured on `weather-12h.mp4`** (48 frames, 12 hours, middle of the disc): mean brightness stays within 4 %, contrast within 7 %; a frame resembles the next at 0.99, and the first at 0.78 after 3 hours and 0.41 after 12. So the pattern renews without pulsing. On `approach.mp4` (96 frames) mean brightness moves by 2.3 of 255 a frame, at most 7, where bright towers enter the view; no page change could be seen in frames looked at.

**Rounds.** Small copies in `rounds/` on the images branch.

| Round | Worst faults seen | Cause fixed |
|---|---|---|
| 1 | tropics solid white, sheets pixelled, thin cloud missing | sign of the cover threshold; march stepped over thin decks |
| 2 | sea milky, all pink, cloud on or off | white balance on the star; film curve; darker mean ground under the air |
| 3 | cirrus like fingerprints; speckle; blocky plants | streaks averaged per size with uneven taps; smoothed rain map |
| 4 | towers were soft spikes, then curtains, then hills | mean density turned into solid billows; no fine 2D detail below 1.6 km; top height freed from the edge |
| 5 | trade cloud like confetti; no storm in view | mesoscale carried by the traced air; new face |
| 6 | grain in shadows; globe too dark | thin decks integrated in closed form; more shadow steps toward a low star |
| 7 | cobbles in rain bands; ring seams; rings in the sky | billows fade in with distance; pages blend; air steps jittered |
| 8 | cones, spray, smooth walls on towers | see 4; heaped flag no longer diluted by thin fronts |
| 9 | one tower wall still a smooth curtain | walls could only be eaten into; air beside a tower is now marked, so they can bulge outward. **Only partly cured:** `plane.png` still shows smooth, grainy patches on two walls. Drawn after the clips and the other near views |

Round 5 made nothing worse. Round 4 did twice (hills, then cliffs), and those steps were undone.

**What still gives it away**
0. From a plane, two tower walls have smooth patches with fine vertical grain. Not understood yet; likely where the column's density is so high that the billow test always passes.
1. Low cloud near the eye is a little soft and round; real cumulus has harder small detail and a flat, dark base.
2. Convective clusters from far away are too evenly white, with blunt edges; more thin ice and a range of tops is needed.
3. Sea ice and land are plain; the sea has no waves close up.
4. The eye of the hurricane is a clean hole.
5. Mars has no craters; Venus is nearly blank in visible light, which is right but dull. In ultraviolet its streaks would show.

**Next pass should try:** the truth tracer on these fields; rain curtains and dark bases; ERA5 and satellite pictures beside ours once the network allows; land from `planet-land`; aurora and airglow from `planet-aurora` on the night side.
