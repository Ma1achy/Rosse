# The sea and the wind

Second pass, 23 Dec 2026. Code: `photoreal/tools/objects/planet-ocean/` (Rust), `planet-water/` (light in any liquid, shared), `planet-wind/` (unchanged). Pictures: branch `cloud/ocean-2-images`. Earlier sources: `ocean-rendering-review.md`. Labels as in `COMMON.md`; OURS marks a choice of our own.

## 1. In short

1. **One renderer, one record.** Calm, hurricane, surf, reef, ice, methane, melt: gravity, density, surface tension, viscosity, absorption, star and air are numbers in a record. No sea has its own path.
2. **A breaker has a hard front and leaves its swept path behind it as lace.** The white share follows the measured law: 0.81 to 0.97 of it, near and far (it was 0.6 to 1.7).
3. **Any coast.** One wave solve on the bed gives turning, bending round headlands, crossing behind islands, where waves break and for how long. Curl, bore, foam and wash follow in closed form.
4. **Below the surface:** the bed through moving water, nets of light, shafts, the bright window overhead, colour lost with depth.
5. **Read cuts are built.** One look at the sea takes 8 to 12 map reads instead of 30. The cheap setting takes one look a pixel, 8 reads, and still looks right; the default takes 2.5 looks, 24 to 33 reads. The cuts add no repeat. Nothing was timed on a GPU.
6. **Light is the same from 60 m to 15 km** within 2 % in the glitter and 5 % beside it.

## 2. Compared with photographs

The network refused every photograph site (list in section 12). But package registries open, and web-page themes on npm carry real photographs. About 240 pictures were looked through; these show sea. None is committed or used as a texture.

| Photograph (npm package) | What it taught | What we changed |
|---|---|---|
| Open sea in haze (`startbootstrap-landing-page`) | long smooth bands, not ripples everywhere; the sea fades into the sky with no line | haze takes its colour from the sky just over the horizon in the same direction |
| Choppy lake or sea beside a pier (`vue-parallaxy`) | at a low angle the water is *sky coloured*, broken by few, short, dark near faces. Ours was the reverse: dark, with bright wires | short waves grouped by the long ones; less drawn short wave in strong wind; mirror slopes weighted by how much the eye sees of them |
| Reef break from the air (`universal-parallax`) | a thin, hard, white front; solid white for some metres behind it; then dots and lace that open toward the back; older foam in front of the next wave | section 5 |
| Rocks from the air (`luna-one`) | white threads that follow the flow, milky water, boulders seen through it | clear water over a real bed, plume milk, hem of foam at the rock |
| Lagoon from the air (`universal-parallax`) | sand almost white, turquoise from depth alone | absorption by spectrum along the bent path |
| Beach after rain, black and white (`now-ui-react-native`) | wet sand is a mirror; thick foam is lumpy, with shade | wet sand mirrors; foam has lumps |
| Cliff coast at low sun (`jquery-backstretch`) | crisp small slopes; white only at the rock's foot | - |

**No photograph of a gale, a hurricane, a wave from inside the surf, ice, or from under water could be found.** Those views were judged against written descriptions and memory only.

## 3. Sources

No paper host opened (section 12), so nothing here was read in full; ABSTRACT means the abstract or a search extract. "Not given" means the extract gave no cost.

| # | Source | Gives | Cost | We take | Read |
|---|---|---|---|---|---|
| 1 | Tessendorf, Simulating Ocean Water (course notes) | Fourier sea, sideways shift, fold as the sign of a break | not given | the method; smallest stretch as the sign of folding | ABSTRACT, PRIOR |
| 2 | Horvath 2015, Empirical directional wave spectra | TMA with measured spreadings; swell parameter | offline | Donelan-Banner spreading | ABSTRACT |
| 3 | [Arc Blanc 2025](https://arxiv.org/pdf/2503.03326) | Donelan below 1.6 of the peak, Banner above, swell | height step 0.376 ms, GPU not named | the same split of the spreading | ABSTRACT |
| 4 | [Bruneton, Neyret, Holzschuch 2010](https://hal.archives-ouvertes.fr/inria-00443630v3) | waves pass from shape to slope to roughness with distance | real time, not given | that idea, for the mean square left out by each blur level | ABSTRACT |
| 5 | [Dupuy, Bruneton 2012](https://liris.cnrs.fr/Documents/Liris-5812.pdf) | foam share over a footprint from the fold's mean and spread | not given | the goal that share must be right at every footprint; our way is a measured level | ABSTRACT |
| 6 | [Heitz, Neyret 2018](https://hal.archives-ouvertes.fr/LJK/hal-01824773v1) | endless texture from three patches; exact for Gaussian input | three patches a read | patches; we add sharp borders | ABSTRACT |
| 7 | [Mikkelsen 2022](https://jcgt.org/published/0011/03/05/paper.pdf) | hexagon tiling without preparation | not given | sharpened weights to skip reads | ABSTRACT |
| 8 | [Sea of Thieves, 2018 talk](https://history.siggraph.org/wp-content/uploads/2022/09/2018-Talks-Ang_The-Technical-Art-of-Sea-of-Thieves.pdf) | crest light from view, star and a peak mask; foam buffer that spreads | not given | closed form for crest light at the default setting | ABSTRACT |
| 9 | [web-ocean](https://github.com/noniv/web-ocean) README | WebGPU sea, six 256² bands | 6 to 8 ms a whole frame at 2560 x 1440, RTX 5070 Ti | proof that this size of sea fits a frame | ABSTRACT |
| 10 | [Callaghan et al. 2012](https://data-ww3.ifremer.fr/BIB/Callaghan_etal_JGR2012.pdf) | 552 whitecaps decay in 0.2 to 10.4 s; area-weighted 1.4 to 4.8 s | - | foam lives 7 s, half of it gone by 3 | ABSTRACT |
| 11 | Monahan and O'Muircheartaigh 1980 | white share against wind | - | the law, held at 16 % | PRIOR |
| 12 | [Holthuijsen, Powell, Pietrzak 2012](https://data-ww3.ifremer.fr/BIB/Holthuijsen_etal_JGR2012.pdf) | whitecaps stop growing; streaks from 25 to 30 m/s; white-out near 40 | - | streaks as a second kind of foam | ABSTRACT |
| 13 | [Koepke 1984 by way of NASA](https://oceancolor.gsfc.nasa.gov/data/reprocessing/r2009/whitecap) | fresh foam reflects about 55 %, a life's mean 22 % | - | 0.32 old to 0.68 fresh and thick: brighter than measured | SECONDHAND |
| 14 | [Benbow 2015, foam in the surf zone](https://apps.dtic.mil/sti/pdfs/AD1009085.pdf) | a foam sheet opens by holes that grow and stretch; rings at its sea edge | - | foam as a sheet with holes, not a sum of dots | ABSTRACT |
| 15 | [Chickadel et al. 2003](https://data-ww3.ifremer.fr/BIB/Chickadel_etal_JGR2003.pdf) | foam patches 1 to 10 m | - | sizes of the lace and its patches | ABSTRACT |
| 16 | [Leibovich 1983](https://ftp.soest.hawaii.edu/kelvin/OCN665/OCN665_full/papers/leibovich_arfm_1983.pdf) | rows from 1 to hundreds of m apart, several at once | - | three spacings together, 4, 11, 34 m | ABSTRACT |
| 17 | [Andreas et al. 2010](https://downloads.psl.noaa.gov/BLO/Air-Sea/onr_droplet/recent_papers/andreas_PRodVel_JGR_2010JC006458.pdf) | spray grows with the cube of the wind, thins upward | - | power 3.4, fall with height | ABSTRACT |
| 18 | [Miller, Shemdin 1991](https://data-ww3.ifremer.fr/BIB/Miller_etal_JFM1991.pdf); [Kudryavtsev, Makin 2002](https://data-ww3.ifremer.fr/BIB/Kudryavtsev_MakinJGR2002.pdf) | short waves are strongest near long crests | - | short waves scaled by the squeeze of the long ones | ABSTRACT |
| 19 | [Thürey et al. 2007](https://matthias-research.github.io/pages/publications/breakingWaves.pdf) | breaking front as a sheet laid on a height field | real time | the curl as a sheet over the solve, not a fluid | ABSTRACT |
| 20 | [Smith and Sprinks by way of Kirby 1992](https://www1.udel.edu/kirby/papers/kirby-etal-icce92.pdf) | mild-slope waves in time; good for a narrow band of periods | - | the wave solve | ABSTRACT |
| 21 | [Jeschke, Wojtan 2017](https://research-explorer.ista.ac.at/record/470), and wavelets 2018 | wave packets that bend round obstacles | real time | not used: needs history; noted for moving obstacles | ABSTRACT |
| 22 | [Ray-traced water caustics, NVIDIA](https://developer.nvidia.com/blog/generating-ray-traced-caustic-effects-in-unreal-engine-4-part-2/) | light dropped as a mesh on the bed | 0.5 to 2 ms, RTX | light dropped on level sheets, no ray tracing | ABSTRACT |
| 23 | [Hayes et al. 2013](https://lamb.caltech.edu/documents/19631/Hayes_et_al_2013.pdf); PlanetWaves 2026 | Titan's waves start at 0.4 to 0.7 m/s; about 0.2 m at 1 m/s | - | tests | ABSTRACT |
| 24 | [Bioluminescence in breaking waves 2024](https://today.ucsd.edu/story/new-study-uses-simulations-to-reveal-bioluminescent-light-intensity-in-breaking-waves) | light follows the overturning crest and bubbles; peak near 475 nm | - | light from fresh foam and plume | ABSTRACT |
| 25 | [Internal waves off the Amazon 2023](https://os.copernicus.org/articles/19/1357/2023/os-19-1357-2023.pdf) | 3 to 10 waves a packet, spacing shrinks backward | - | wave trains | ABSTRACT |
| 26 | [Wētā's water, Unity 2022](https://unity.com/blog/industry/technology-behind-avatar-the-way-of-water); [The Good Dinosaur 2016](https://history.siggraph.org/wp-content/uploads/2022/09/2016-Talks-Reisch_Simulating-Rivers-in-The-Good-Dinosaur.pdf) | each state of water has its own model; foam lit as a scattering volume | offline | split into sheet, lace, plume, spray | ABSTRACT |

## 4. Waves

- **Spectrum** (`spectrum.rs`): as before, with Donelan-Banner spreading, growth pushed by the weight of the gas and held back by the liquid's viscosity. Measured slopes level off in gales, so the short waves do too.
- **Short waves ride on long ones** (`tiles.rs`): scaled by `exp(a x squeeze)`, with the mean square kept. Above 9 m/s part of the short waves is counted as roughness and not drawn (OURS).
- **Crests may not run through themselves:** beyond an rms stretch of 0.17 the sideways shift is held back.
- **Mesh** starts at the rest place of the water that now stands under the camera. This removes the blank strip near the eye (fault 11).

**Repeat test** (`planet-ocean check`; strip 8.2 x 0.5 km, highest match with itself beyond 500 m)

| Reading | Highest match | Rms |
|---|---|---|
| Full patches on every band | 0.021 | 0.0058 |
| Full on two bands, sharp borders on the rest (default) | 0.020 | 0.0058 |
| Sharp borders on all (cheap) | 0.018 | 0.0057 |
| One tile side by side | **0.395** at 2972 m | 0.0219 |

## 5. Foam (`foam.rs`, `planet-water/src/foam.rs`)

- **Birth.** A page keeps the strongest fold of the last 11 s and its age. Where the fold passed a level, that place broke.
- **Life** falls from 0.96 to 0 in 7 s from the moment of breaking, whatever the strength. So the whole path of a crest stays white and opens toward the back.
- **Lace.** Every place of one 1024² map has a number u spread evenly over 0 to 1: the life at which it goes bare. Cell walls last longest. Sheet, holes, lace, threads and dots are one map at falling life.
- **Right share by construction.** The level for breaking is solved from a wide sample of the same sea, with the tearing noise in it. The level for the lace is a table of 27 footprints x 33 shares. Test: asked for 0.4, 5, 30, 60 and 90 %, at footprints from 1 cm to 8 m, it gives them within 2.5 points.
- **Beyond the pages** breakers are lumps of moving noise with the same share.
- **Hurricane:** streaks of old foam from 18 m/s, drawn out along the wind, over the whitecaps.
- **Plume:** bubbles 1 to 2 m deep; pale green round the foam.

## 6. Coast (`shore.rs`)

The mild-slope equation is stepped on a map of 420² to 1040² texels for some 750 to 3000 steps (1 to 8 s on 4 threads, once, on a worker). It leaves 8 numbers a texel: strength and phase, way of travel, wavenumber, metres run since breaking, height, averaged depth. A place then needs **one map read** and closed forms:

| Stage | How |
|---|---|
| Steepening, leaning | height over depth; exact inputs, shape by hand |
| Curl | the top runs ahead, its tip is thrown out and falls; a sheet with two sides. Drawn by hand |
| Bore | rough roller, height held to the depth |
| Foam | life by time since the front passed; three waves remembered |
| Wash | thin sheet up the sand with a white hem; level water between rocks |

Beds are stand-ins for `planet-land`: beach with bars and rips, cove with reefs, islands, rocks, lagoon.

## 7. Light

- `planet-water` has the record and tables: 31 bands from 400 to 700 nm, folded to colour for the star at hand. Depth takes red first; pigment, silt, dissolved matter and chalk are amounts. **Rivers and lakes should use it as it is** (`RIVER`, `LAKE`). `cloud/rivers-lakes` does: its copy of the optics is identical to this one, but its `planet-water/src/foam.rs` is from commit f3d17f02. **Take the newer file when merging:** it keeps the share right for faint foam and hides the square of the map.
- **Light through crests:** single scattering along the bent line of sight, with the true way in from the lit side (reference), or a closed form (default).
- **Nets of light:** star rays bent by the surface and dropped on level sheets at growing depths; energy is kept. They light the bed and the shafts.
- **Sky:** `planet-clouds` fourth pass, drawn once as five square faces with clearness (`skies.sh`). The same cloud gives picture, mirror image and shadow on the sea. Shadows are read from the clearest spot within 4 km, as if the camera stood there; the sky picture stays the same (OURS). Views from orbit are drawn without cloud: the cloud pictures carry no clearness over ground, so they cannot be laid over. `cloud/sky-light` is a truth tracer and not yet a source of skies.

**Same light at every height** (default setting, no air; over the 60 m value)

| | 240 m | 1 km | 4 km | 15 km |
|---|---|---|---|---|
| In the glitter | 1.00 | 1.01 | 1.02 | 1.02 |
| Beside it | 0.98 | 0.96 | 0.95 | 0.95 |

## 8. Other seas

| View | Numbers changed | State |
|---|---|---|
| `titan` | methane, g 1.35, gas 5.4 kg/m³, haze | waves start near 0.45 m/s, inside the 0.4 to 0.7 published; 0.2 m at 1.1 m/s; theoretical |
| `heavy` | g 25 | short, low waves for the wind |
| `red-dwarf` | star 3050 K | clear sky; water goes nearly black |
| `thick` | dense air, cloud lid | theoretical |
| `lava` | density, viscosity, 1420 K, crust from the lace map | falls out of the same code, but the crust is plain; `planet-lava` owns it |
| `floes`, `pancakes` | ice cover | short waves die, swell passes; shapes approximate |
| `glow` | plankton that lights when stirred | strength OURS |
| `bloom`, `orbit`, `trains` | chalk and pigment, film, wave trains | carried by eddies: water followed backward on a worker |

## 9. What we must build

Paths under `photoreal/src/`. Costs are counts, not timings. No GPU version exists.

| Piece | Exists | Missing | Memory | Cost | Needed at | Cheapest / better |
|---|---|---|---|---|---|---|
| Wind pages | `planet-wind`, CPU | upload | 2.4 MB | worker | always | globe / pages |
| Tiles | none | start values, time step, Fourier transform, mips | long bands: height and shift, slopes and stretch, squares; short bands: slopes and squares. 5 x 512², about 42 MB; 256²: 10 MB | 470 M flops a frame at 512², 105 M at 256² | below 50 km | 256² / 512² |
| Patch reading | none | WGSL; full weights on 2 bands, weights to the 6th power with a cut on the rest | - | 7.9 reads a look, all in | bands wider than a pixel | sharp borders / full |
| Height page | the hard surface of `planet-surfaces.md` | redrawn each frame, laid out from the foot point | 6 MB | 0.8 M texels x 6 reads | below 5 km | 256² / 512² |
| Foam pages | none | one step a frame, two numbers; level solved from a 128² sample every half second; 27 x 33 table; lace map | 3.1 MB + 5.6 MB | 0.8 M texels x 12 reads | wind above 4.5 m/s, below 6 km | law and noise / pages |
| Sea light | none | mirror (1 to 3 dome reads), glitter, crest, foam (2 lace, 1 page) | tables 5 kB | about 450 operations a look | every sea pixel | one node / three |
| Coast | none | solve on a worker (Rust to WASM); closed forms in surface and light | 32 B a texel: 5 to 17 MB a coast | 1 to 2 reads and 150 to 400 operations | below 2 km from land | foam lines / curl |
| Bed through water | land pages | bent path, one land read more | - | 1 land read, 1 table read | depth under 25 m | tint by depth / bed |
| Nets of light | none | 512² rays dropped on 6 to 9 sheets by additive points | 512² x 8 x 2 B = 4 MB | 2 M points a frame | under water, clear shallows | 3 sheets / 8 |
| Under water | the march | shafts as 12 to 20 steps through the sheets | - | 20 to 40 reads a pixel | camera below the surface | haze / shafts |
| Spray, fog | one march | layer whose source is the foam below | - | 14 steps with noise | wind above 14 m/s | even / torn |
| Ice | none | cells in height and light | - | 4 to 6 cell looks | cold seas | floes / all |
| Eddies | none | worker page: plankton, film | 1400² x 4 B = 8 MB | seconds, once | above 10 km | 512² / 1400² |

**Reads a lit pixel, tile maps only** (measured by counting; four samples a pixel share them in our pictures)

| Setting | Tiles | Looks at the sea | Mirror nodes | Reads, breeze from a boat | Reads, gale from a cliff |
|---|---|---|---|---|---|
| 0 reference | 512² | 7.3 | 3 | 127 | 117 |
| 1 default, full patches everywhere | 512² | 2.5 | 3 | 35 | 41 |
| 1 default | 512² | 2.5 | 3 | **24** | **33** |
| 2 cheap | 256² | 1.0 | 2 | **8.5** | **7.5** |

Beside the reference (`tiers-2.png`, lower half of the picture):

| Setting | Brightness, breeze and gale | Fine contrast | To the eye |
|---|---|---|---|
| 1 default | 0.92, 0.96 | 1.08, 1.09 | same waves and foam; crests less green |
| 2 cheap | 1.10, 0.86 | 1.06, 0.86 | other waves from the same spectrum; fewer small ones near the eye |

With one mirror direction the cheap setting was 19 % too bright with 1.66 times the fine contrast, and looked like wire. The second direction costs one dome read.

**One frame at 3024 x 1890, sea over 60 %** (3.4 M pixels, one sample each, the rest left to the frame before): cheap 27 M tile reads, default 80 to 110 M. The first pass needed 103 M at a single look, so the cheap setting is the real saving: a quarter. Light at half rate beyond 2 km is **not built**. Whether any of this is 4 ms on a laptop is **not known**: nothing ran on a real GPU, and 4 ms over 3.4 M pixels is only 1.2 ns a pixel.

**Cheapest setting that still looks right: 2.** Use 1 for stills and within some 5 m of the water.

**Build order.** 1. Slope-only sea from orbit with eddies. 2. Tiles, sharp patches, light. 3. Height page from the foot point. 4. Foam pages, lace, table. 5. Coast solve on the worker. 6. Bed through water, nets. 7. Under water, spray, ice.

**Tests:** 13 in `planet-ocean`, 7 in `planet-water`, all pass. `planet-ocean check` prints the repeat and light tables. `steady.py` looks for pops in clips: over 72 frames each, the change from one frame to the next never exceeds 1.45 times its median in all five.

## 10. Exact and approximate

Exact: dispersion, Fourier sum, variance kept by patches, mirror and bending, glitter for Gaussian slopes, white share, energy of the nets. Published fits typed from memory: absorption, pigment, spectrum. Approximate: loss by breaking, crest light at the default setting, spray, ice, facets hidden behind others. By hand: the curl, foam's reflectance, spray's density, beds.

## 11. What still gives it away

Judged in our own pictures at full size.

1. **Gale from a boat.** Foam is convincing where a breaker has passed; between breakers crests are too round and short waves look a little like cloth. A real gale has steeper, broken crests and torn spray.
2. **Hurricane.** Sea and air are white now, but the picture is flat: streaks are too parallel, spray is an even veil, not torn sheets, and big waves can hardly be told apart.
3. **Reef and surf from above.** The front is right; the trail is still a fine stipple where the photograph has threads of 1 to 3 m. On the beach a faint line crosses the shallows where one wave hands over to the next.
4. **Curl.** It hangs over and tears, but its tip falls as a sheet; no splash rises where it lands, and no spray blows back from the crest.
5. **Rocks** are stand-ins: spikes and a stretched look on steep faces, since the height map cannot hold overhangs. Water meets them without splash.
6. **From orbit** slicks still look a little like marbled paper, and there is no cloud. The bloom is too even in colour.
7. **Calm sea from an aircraft** is nearly empty: swell and haze only.
8. **Under water** coral is lumps with colour; there are no branches, no fish, no sea fans. Specks are round dots.
9. **Lava** has bright flakes on a dark sea instead of cracks between plates. `planet-lava` does it better.
10. **Ice.** Pancake rims are too clean. Floes lack snow drifts at true size.
11. **Fog** is even; there are no banks. `planet-clouds` pass 4 has them.
12. **Wakes behind rocks, tide lines and drifting currents** are not built. Rips exist only as gaps in the bar where waves break less; swell bends and crosses behind islands.
13. The sky comes from one stored place, so its cloud stands still in the clips.

**Next pass:** photographs of gales and hurricanes first; then crests that lean and spill in the open sea, using the surf's front; spray as sheets from those fronts; foam threads that follow the flow; real coasts from `planet-land`; then the GPU version of steps 1 to 4.

## 12. What could not be opened

Refused by this session's network settings on 23 Dec 2026: Wikimedia Commons and Wikipedia, NASA (Earth Observatory, image library, astronaut photographs, Visible Earth), NOAA (photo library, weather.gov, ocean service), Library of Congress, Internet Archive, Flickr, Unsplash, Pexels, Pixabay, Openverse, arXiv, HAL, JCGT, Copernicus journals, AMS journals, Semantic Scholar, GDC Vault, Crytek, TU Wien, Clemson (Tessendorf). Web search answered with extracts only.

**To ask for:** NOAA's sea state photographs (`weather.gov/media/marine/SeaState.pdf`), Commons categories for whitecaps, breaking waves, pancake ice and sun glint, and sources 5, 10, 12 and 14 above in full.
