# How others draw clouds, and what clouds are

23 Dec 2026. For `planet-clouds.md`. Labels as in `COMMON.md`.

**Access.** This session's network allowed web search and GitHub's raw files. arXiv, journals, talk slides, agency image sites and Wikipedia were refused. So READ means a page opened in full on GitHub. ABSTRACT means the search tool returned text of the paper or talk itself. SECONDHAND means another page says it. PRIOR is memory, and needs one look before a number is frozen into a shader. No photograph could be opened here: the comparison with satellite pictures is with descriptions and with memory of well-known images, not side by side.

## 1. Film and games

| Source | What looks good | Method | Reported cost | What is wrong or missing | What we take |
|---|---|---|---|---|---|
| Schneider 2015, Horizon | cauliflower tops, dark bases | 2D weather map, height profile per type, noise eroded at the edge, march | under 2 ms on PS4 (ABSTRACT) | one layer; a dome, not a planet | type decides profile |
| Schneider 2017, Nubis | authored skies | same, better noise | 0.2 to 5 ms for the line of work (ABSTRACT) | needs an artist's map | - |
| Schneider 2022, Nubis Evolved | storms, flying near | height range per place in a 2D field | about 2 ms for the definitions (ABSTRACT) | still 2.5D | base and top stored per column |
| Schneider 2023, Nubis Cubed | flight through cloud | true voxels, light sampled on a voxel grid | on PS5; number not found | authored volumes, local | light depth from a coarse grid near the eye |
| Student version of it, "Frostnova" | close to the talk | three channels: profile, detail type, density scale; 128^3 noise, two "billow" and two "wispy" channels | - | README only (READ) | one repeating 128^3 noise block |
| "Meteoros" | Horizon look | one frame in sixteen reprojected | under 3 ms at 1080p, GTX 1070 laptop (READ) | flat world | cost guide |
| Hillaire 2016, Frostbite | right brightness steps | energy-keeping step integral, two-lobe phase, several damped "octaves" for multiple scattering | not found | octave sum 68 % off in flux against our truth (DERIVED by planet-atmospheres) | the step integral |
| Hillaire 2020, Unreal | sky from ground to space | small tables | iPhone 6s to PC (ABSTRACT) | thick air goes dark (DERIVED, same source) | layout; closure replaced |
| Unreal volumetric cloud docs | works from ground to orbit | march plus Beer shadow map; ground light optional | one octave advised for games (ABSTRACT) | material is up to the user | sun depth can be a map |
| Unity HDRP cloud docs | storm, sparse, overcast presets | cloud map with cumulus, alto and cumulonimbus channels; density, erosion and shade curves by height | - | tiled map; no view from space described (READ) | separate layers with own maps |
| Bauer 2019, Red Dead Redemption 2 | distance haze and cloud agree | march; extra octaves of direct light (SECONDHAND through a Disney paper) | not found | details not reachable | one light model for air and cloud |
| Flight Simulator 2020 | real weather | forecast sections drive the cloud, not airport reports (SECONDHAND, forum) | not found | method unpublished as far as we found | clouds must come from a weather state |
| Far Cry 6 | tropical states | scattering, volumetric cloud and fog set by weather state (SECONDHAND) | - | no method given | - |
| takram three-geospatial clouds | large scenes on a real globe | four layers in one texture, cascaded Beer shadow maps, temporal upscaling | M3 Max, 4K: 92-95 frames/s "High" with upscaling, 31 without (READ) | weather tiled, seams at cube edges; every base at one height; no view from space yet (their own list) | the best cost guide we have; avoid their three faults |
| leoawen planetary clouds | orbit to ground in a browser | noise baked at start, one global map (READ) | - | no weather, no measured light | - |
| Michelic 2018; Kerbl 2019 | ground to space, shadows, shafts | tiled cloud map on a procedural planet (ABSTRACT) | not found | repeats | proof that one march can do it |
| Loboda 2025 | world-size skies in WebGPU | simple, non-physical light (ABSTRACT) | not found | light | - |

## 2. Papers on light in cloud

| Source | What it gives | Limits | What we take |
|---|---|---|---|
| Wrenninge, Kulla, Lundqvist 2013 | multiple scattering as a sum of softened single scatterings; thick cloud needs 100 bounces (ABSTRACT) | fitted by eye | replaced by a diffusion source |
| Bouthors, Neyret, Lefebvre 2006 | layer clouds: Mie scattering many times, light bouncing between ground and base, in real time (ABSTRACT) | flat layers | sky and ground light belong on the base |
| Bouthors et al. 2008 | each pixel gets a slab fitted to the "collector area" where its light entered (ABSTRACT) | 2-10 frames/s in 2008 | slab solutions are the right building block |
| Kallweit et al. 2017 | names the look: dark edges, silver lining, white inside; a network predicts the light (ABSTRACT) | seconds a frame; large network | our check list of features |
| Novák, Selle, Jarosz 2014 | ratio and residual tracking: transmittance without bias (ABSTRACT) | noise | for the truth tracer |
| Georgiev et al. 2019 | transmittance as integrals; null scattering is a control variate (ABSTRACT) | - | same |
| Miller, Georgiev, Jarosz 2019 | paths through null collisions can be weighted together (ABSTRACT) | - | same |
| Bitterli et al. 2018 | light in media whose gaps are correlated, so not exponential (ABSTRACT) | no real-time use | **the reason a mean density is wrong for broken cloud**: sections 4 and 6 of the design |
| Kutz et al. 2017 | many wavelengths in one path (title only) | - | - |
| Bruneton & Neyret 2008; Proland | air from ground to space, with cloud and planet terrain | cloud details not found | - |
| DreamWorks 2012; Disney 2021 (Raya) | artists shape light with a few numbers (ABSTRACT) | taste, not physics | - |
| Hädrich et al. 2020; Amador Herrera et al. 2021; "Cyclogenesis" 2024 | simulated thunderheads, fronts, hurricanes (ABSTRACT) | regions, not a planet | simulation is what makes weather look like weather |

## 3. Clouds from orbit, and their physics

| Fact | Value | Label and source |
|---|---|---|
| Global cover | 0.686 all, 0.374 high, 0.266 middle, 0.353 low (March 2008, lidar); four long records about 0.65 | ABSTRACT, CALIPSO product notes; Karlsson & Devasthale 2018 |
| By latitude | high cloud falls from the tropics to the poles; low and middle cloud grows | ABSTRACT, ISCCP |
| Sizes | one power law, exponent 1.66 +- 0.04, from 0.1 to 1500 km; fewer above | ABSTRACT, Wood & Field 2011 |
| Caution | the picture's own size bends such laws | ABSTRACT, DeWitt & Garrett 2024 |
| Perimeter dimension | 1.35 +- 0.05 | SECONDHAND, from `planet-atmospheres.md` |
| Cells over sea | open and closed, 10-40 km; closed turns to open downwind, with rain | ABSTRACT, McCoy et al.; Wood et al. 2011 |
| Cloud streets | spacing 2-6 times the depth of the mixed layer (1-2 km); up to 10-20 times over winter seas; widen downwind | ABSTRACT / SECONDHAND, Renfrew & Moore 1999 and others |
| Trade cumulus | "sugar, gravel, fish, flowers"; gravel arcs about 20 km, flowers 100-200 km | ABSTRACT, Stevens et al. 2020 and an EGU abstract |
| Storm clusters | tops below -70 C over 1e5 km2, far more than one storm; anvils often only 1-2 thick at their edges | ABSTRACT, Houze 2004; anvil study |
| Overshooting tops | colder than the air around | ABSTRACT, NOAA |
| Hurricane eye | 20-65 km typical, 4 to 370 seen; wall slopes outward, more for large eyes | SECONDHAND, NOAA, NPS; ABSTRACT 2014 radar study |
| Comma cloud | warm air rides over the front and wraps round the low; dry air from above cuts the slot | ABSTRACT, Eumetsat manual, Reading |
| Limb by day's end | orange lowest layer, a thin brown edge at its top, then white to blue, then black | SECONDHAND, NASA |
| Earth's brightness near full phase | mean reflectance 0.35 at 340 nm, 0.28 at 443, 0.22 at 680, 0.25 at 780 | ABSTRACT, DSCOVR EPIC study (PMC6800679) |
| Global models at 5 km or finer | hard to tell from a satellite picture | ABSTRACT, DYAMOND (Max Planck) |
| Lightning | the light source is small, median 3 km; one flash lit 10,600 km2 | ABSTRACT, Peterson 2021 |
| Titan | methane cloud near the summer pole and at 30-38 and 44-50 degrees; 7-10 m/s | SECONDHAND, NASA 2017 |
| Venus | deck top near 70 km, drops 1-3 um | SECONDHAND, MPS lecture |
| Mars | water ice near aphelion and over high ground | SECONDHAND, NASA |
| Hot giants | clouds expected on the night side | ABSTRACT |

## 4. Weather from coarse models

| Source | What it gives |
|---|---|
| Held & Suarez 1994 | a whole circulation from a temperature relaxation and surface drag (ABSTRACT) |
| Thatcher & Jablonowski 2016 | the same with water: condensation, mixing, exchange with the sea (ABSTRACT) |
| Frierson 2007 | simple convection: relax toward the lifted parcel's path (PRIOR) |
| Pierrehumbert & Yang 1993; Sutton et al. 1994; Hu & Pierrehumbert 2001 | coarse winds alone hold the fine filaments: follow the air backward from every fine point (ABSTRACT / SECONDHAND) |
| Two-layer models (Lapeyre; Venaille) | cheapest storms, but fail near the equator, where rotation has no hold (ABSTRACT) |

## 5. What procedural versions get wrong

1. Noise decides where cloud is. Then no picture reads as weather, whatever the shading.
2. The noise is stretched by a long trace and then cut at one level: marbled paper. This was our own first globe.
3. One height and one thickness. Real pictures are mostly thin cloud, with a few very thick places.
4. One texture for all kinds.
5. Every base at the same height, every edge equally soft.
6. The mean density of broken cloud is used as if it were even: too bright from afar, and a jump on approach.
7. Clouds and air lit by different rules, so cloud never sinks into haze.
8. Seams at cube faces, and visible repeats.
9. Patterns that boil, or shear into threads, when time runs.

## 6. Ranked choice

1. **Simulate the weather, coarsely, with real equations.** One global state decides everything. (Chosen.)
2. **Sharpen it by following air backward**, not by adding noise. (Chosen.)
3. **Give each kind of air its own small-scale pattern**, with sizes from measurement. (Chosen.)
4. **March one field everywhere**, columns with base, top and density, plus solid billows near the eye. (Chosen.)
5. **Light by a slab diffusion source** with two depths, fitted to path tracing. (Taken from `planet-atmospheres`.)
6. Voxel storms from a local simulation, as Nubis Cubed or Stormscapes: best close up, heavy, and it must agree with the page. A later step for hero storms.
7. A network for the light: good, but memory, portability and trust speak against it.
8. Octave sums: cheap, wrong by tens of percent.

## 7. Target list, from the sources above

Dark edges; silver lining toward the star; white interior; flat dark base; hard cauliflower side against soft ice; thin cloud commoner than thick; comma storms with a dry slot; open and closed cells; streets; anvils with fibres downwind; overshooting lumps; an eye with a clear centre; blue haze over far cloud; shadows on sea and lower cloud; red light at the day-night line; layered limb. `planet-clouds.md` marks which are shown.

## 8. Downloads to ask for

Access to arXiv, `advances.realtimerendering.com`, NASA Worldview and Earth Observatory pictures, ERA5 zonal means, and EPIC disc spectra. Each would replace a PRIOR or ABSTRACT number with a read one, and the pictures would allow a real side-by-side.

## 9. Third pass: what was looked up, and what it changed

23 Dec 2026. Web search answered; every page and picture host tried was refused again (Wikimedia, NASA Earth Observatory, Worldview, GIBS, the astronaut photo archive, NOAA, arXiv, Copernicus, the SIGGRAPH course site). So all rows are ABSTRACT or SECONDHAND: text the search returned, not pages read. **No photograph was compared side by side.**

| Fact | Value | Source as named by the search | Used for |
|---|---|---|---|
| Slope of the eye wall | about 45 degrees from vertical in one storm; leans outward with height, more upright in small eyes | ECMWF note on EarthCARE and Humberto; Jorgensen 1984 | bowl of the eye; a test holds it at 30-65 degrees |
| Look of the eye | a bowl like a stadium; low cloud can fill the floor | Canadian weather service; NOAA flight summary for Mitch | floor of low cloud, central knot |
| Spokes at the shield's edge | 10-20 km apart (Talim 2017 study); about 75 round Isabel, 10 km (Knox 2010); most 10-15, range 5-50 (2009 study) | J. Atmos. Sci. 78; Weather and Forecasting 24 | outflow fibres |
| Closed cells | width 28 (1970s), 30-40, or 35-40 times the layer's depth | Wood & Hartmann 2006 and others | cells of 21 and 38 km |
| Open cells | about 15 times the depth; mean 30 km against 32 for closed | 1970s North Atlantic and Pacific data | taller rims, same spacing |
| Closed to open | a zone 20-30 km wide with thick, raining "boundary cell" cloud | VOCALS flight study, Wood | pattern turns inside out as the sheet thins, corners tallest |
| Cumulus sizes | power law with exponent near 2 (trade cumulus), 1.66 for all cloud; whether it breaks is disputed | Atmos. Chem. Phys. 11 and 24; Wood & Field 2011 | every size within each family, small ones more often |
| Fall streaks | crystals falling through a wind that changes evenly with height trail in parabolas | Ann. Geophys. 20 | hooks: the ice layer is read where its crystals started |
| Glory | ring size goes as wavelength over drop size; scattering angle 170-180 degrees; cloud bow at 130-160 | npj Clim. Atmos. Sci. 2022; Mayer 2004 | phase tables by wavelength |
| Film and game light | light depth on a coarse grid near the eye; dark edges and inner glow named as targets | Nubis Cubed abstract | star depth block |
| Reprojection | a quarter of the pixels: 3.27 to 1.04 ms plus 0.37 ms to rebuild (Vulkan hobby renderer); 6-8 ms at one in 16 on a GTX 960 (forum) | GitHub, GameDev.net | cost guide only |

What we did not find: a published timing at 4K for one pixel in 16, or numbers from the Nubis Cubed talk itself.

## 10. Fourth pass: shapes, fog, and the first real pictures

23 Dec 2026. Labels as before. Web search answered. **Refused by the network:** Wikimedia and Wikipedia, NASA (Earth Observatory, Worldview, GIBS, the astronaut archive, the image library), arXiv, Copernicus, Guerrilla, the SIGGRAPH course site, Hugging Face, Unsplash. So literature rows are ABSTRACT or SECONDHAND: text the search returned, not pages read. No ground or aircraft photograph could be opened.

**Open, and new: NOAA's public store of GOES-16 data.** Six windows of the 0.64 um band at 0.5 km were read by byte ranges, 6 to 30 MB each: closed cells off Chile (17 Oct 2020), trade cumulus near Barbados (2 Feb 2020), a storm day on the Great Plains (22 May 2021), a North Atlantic winter storm (14 Feb 2020), open cells in the Southern Ocean (18 July 2020), Amazon storms (20 Jan 2020). MEASURED here, for study only; the pictures are not in the repository.

What they taught, against our third pass:

| Real | Ours, third pass |
|---|---|
| Closed cells are **one unbroken layer**. Mean reflectance .40; it varies by only 4 to 12 % in any band of sizes from 1.6 to 50 km, more at the large end | white floes on black sea, all contrast at 20 km |
| Creases are thin, feathery and dim, each size bent by the next smaller | clean polygon edges |
| Clearings are rare rifts and pockets 30-60 km wide with bright lace inside | gaps between all cells |
| Trade cumulus: a dust of clouds at the limit of sight, gathered in clumps and arcs 30-100 km wide, with quite empty sea between | middling clouds spread evenly |
| Storm tops: small knuckled domes in wide smooth ice; fringe in threads along the outflow, blunt against the wind | bright towers with raised rims |
| Rows turn to open cells over some hundreds of km, without an edge | two patterns side by side |

### Clouds: numbers looked up

| Fact | Value | Source as named by the search | Used for |
|---|---|---|---|
| Sizes of cumulus | power law at small sizes; fitted exponents run from 1 to above 3; flatter slope with more shear | Neggers et al. 2003; Savre & Craig 2023; Yamaguchi et al. | families with every size inside; many small |
| Closed cells | width 30-40 times the layer's depth, 10-60 km; ratio grows from sunrise to just after noon | GOES study, ACP 2026; Wood & Hartmann 2006 | sizes 64 to 0.15 km nested |
| Largest stable cell | 32-64 times the depth | same line of work | largest size |
| Edge of cumulus | a sinking shell of air cooled by evaporation; cores can stay undiluted | 10 m simulations (OSTI 1980919) | edges dry and frayed, hearts full |
| Water | share of the undiluted value falls with height, to about .2 near tops 3 km up | Warner through Albrecht et al. 1990 | extinction by height |
| Rising thermals | ring vortices; radius grows by about .15 of the height gained; wide updraughts break into chains | Morrison, Peters, Varble et al. 2020-2023; Romps & Charn | `grow.rs` |
| Pouches (mammatus) | 1-3 km wide, about .5 km deep, some 10 minutes each | Schultz et al. 2006 through Wikipedia | under-face of anvils |
| Overshooting top | acts on the wind like a hill; a hydraulic jump behind it lifts ice above the anvil | O'Neill et al. 2021 | rings and dome; the plume itself is not drawn |
| Anvil | large crystals gone in 2 h; thin ice lasts days; water falls with distance from the core | ACP 2023 and others | thinning by distance run |
| Shelf and wall cloud | wedge along the gust front; blocky lowering from the rain-free base; flanking line stair-steps up | US National Weather Service guides | `grow.rs: skirts` |
| Fall streaks | shear with even fall speed gives parabolas | Marshall 1953 through Hogan & Kew | as in the third pass |
| Rows | 2-10 times the layer's depth apart; need over 12 m/s in one flight study | Brummer and others; ACP 2025 | unchanged |
| Lee waves | 5-35 km long, 10 on average; set by wind and stability, not by the hill | Eumetsat manual | `relief.rs: wave` |
| Banner cloud | lift on the lee side up to the summit; needs moist air more than a clear vortex | Matterhorn studies 2013-2025 | cap and banner rule |
| Fallstreak holes | 10-50 km across; grow in the first hour | GOES count of 92 over Texas; Heymsfield et al. 2011 | holes in middle cloud |
| Morning Glory | 1-2 km deep, base often 100-200 m, 100 to 1000 km long, 10-20 m/s; an undular bore | Munich pages; Wikipedia | roll clouds |
| Billows | 3.7 km apart, about .3 as deep as wide, in one radar study | Luce et al. 2018 | ripples |

### Fog: numbers looked up

| Fact | Value | Source as named by the search | Used for |
|---|---|---|---|
| Life of radiation fog | forms shallow and clear above; billows appear as it deepens; rolls and cells while it breaks up | Nakanishi's simulations | texture by depth and speed |
| End | half of 250 cases turned into low stratus lasting over 2 h; water falls below what fills the layer | ACP 2016-2019 | lifts, thins, breaks |
| Limits | no fog where vertical wind variance is above .005 m2/s2 | LANFEX studies | clear, calm night assumed |
| Valleys | optical depth is set by drainage against formation, and differs between and inside valleys | LANFEX, Teme valley | the flow solver |
| Cold pools | flow down the sidewalls first, then a deep inversion: 22 K in 100 m in one basin | Clements et al. 2003 | same |
| Where it pools | flat ground, inward curvature, low against the surroundings | Lundquist et al. 2008, SECONDHAND | falls out of the solver |
| Sea fog | goes inland through gaps lower than its top, and over them; into river valleys at night, back by day | US Geological Survey; Eureka study | same solver |
| Steam | cells drawn out along the wind, columns where three meet; 2-30 m over lakes, up to 500 m; 20 K difference, 4 K seen | SkyBrary, Wikipedia | steam |

### How others build clouds

| Source | Method | What we take |
|---|---|---|
| Bouthors & Neyret 2004 | a hierarchy of round blobs living on one another (ABSTRACT) | lobes on lobes; ours come from thermals and roll with time |
| Schneider 2023, Nubis Cubed | voxels with shape, detail kind and density; a distance field to leap by; detail added on reading (SECONDHAND) | the same split; distance and dryness, two numbers a voxel |
| Horizon, Burning Shores | shapes modelled by hand, then run through a fluid solver (SECONDHAND) | - |
| Houdini cloud tools | spheres, smoothing, billowy then wispy noise, density from distance to the surface (ABSTRACT) | the order: shape, lobes, fray, profile |
| Webanck et al. 2018 | primitives by cloud kind, morphing (ABSTRACT) | - |
| Stormscapes 2020; Weatherscapes | simulation at interactive rates over 10-20 km; pouches, holes (ABSTRACT) | proof that causes give the shapes |

Not found: millisecond figures for Nubis Cubed; any published method for fog that pools in terrain in real time; a law for spacing of anvil fibres.
