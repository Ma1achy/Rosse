# Rivers, falls and lakes: sources

**Read this first.** No paper was opened for this file. The session's network settings block every site we tried, for both the shell and the fetch tool. Only the web search worked. So there are 0 READ and 0 ABSTRACT labels here.

Labels:
- **SEARCH**: seen only in a search summary. The summary can be wrong.
- **RECALL**: from memory. No source shown to us confirms it. Check it before you rely on it.
- **DERIVED**: our own algebra. It is only as good as its inputs, which are named.

Each number has its own label. A paper can be SEARCH while a number credited to it is RECALL.

Symbols: `Q` discharge (m3/s), `q` discharge per metre of width (m2/s), `h` depth (m), `W` width (m), `R` hydraulic radius (m, close to `h` in wide rivers), `S` slope (m/m), `U` mean speed (m/s), `g` gravity (m/s2), `Fr = U / sqrt(g h)`.

## What we take, in one table

| # | Quantity | Formula | Units and range | Source | Label |
|---|---|---|---|---|---|
| 1 | River size growing downstream | `W ~ Q^0.5`, `h ~ Q^0.4`, `U ~ Q^0.1` | Average exponents. Individual rivers vary | Leopold & Maddock 1953 | SEARCH |
| 2 | Same place, changing flow | `W ~ Q^0.26`, `h ~ Q^0.40`, `U ~ Q^0.34` | Use for flood and drought states | Leopold & Maddock 1953 | RECALL |
| 3 | Bankfull gravel river | `q* = Q / (sqrt(g) D50^2.5)`; `W = 4.63 (Q^0.4 / g^0.2) q*^0.0667`; `h = 0.382 (Q^0.4 / g^0.2)`; `S = 0.101 q*^-0.344` | SI, `D50` in m. Single channel only | Parker et al. 2007 | RECALL |
| 4 | Gravity effect on size | From row 3: `W ~ g^-0.23`, `h ~ g^-0.20`, `S ~ g^0.17` | Against Earth, same `Q` and `D50`: Mars `W` x1.25, Titan `W` x1.6 and `S` x0.7. A separate Mars paper also uses `g^-0.23` (SEARCH) | Row 3 | DERIVED |
| 5 | Mean speed, any depth | `U = sqrt(g R S) a1 a2 x / sqrt(a1^2 + a2^2 x^(5/3))`, `x = R / D84` | `a1 = 6.5`, `a2 = 2.5` (SEARCH). Tested for `x` from 0.1 to over 30 (SEARCH) | Ferguson 2007 | Form RECALL |
| 6 | Steep stream roughness | `n = 0.39 S^0.38 R^-0.16`, `R` in **feet**. In metres the 0.39 becomes 0.32 (DERIVED) | `S` above 0.002. Error about 28% | Jarrett 1984 | SEARCH |
| 7 | Surface speed | `U_surface = U / 0.85` | Measured ratio 0.79 to 1.72 in one study | USGS practice | SEARCH |
| 8 | Speed across the river | `u(y) = U_c (h(y) / h_c)^(2/3)` | `c` means the deepest line. From Manning with one slope and one `n`. Weak near banks | Manning | DERIVED |
| 9 | Standing wave length | `L = 2 pi U^2 / g`. At finite depth solve `U^2 = (g/k) tanh(k h)` | m. The second form has a solution only for `Fr < 1`. At 2 m/s on Earth, `L` = 2.6 m | Kennedy 1963 | SEARCH (deep form), RECALL (depth form) |
| 10 | Rooster-tail waves with short crests | `U^2 = (g L / 2 pi) sqrt(1 + (L / Lt)^2)` | `Lt` is the wavelength across the flow, m | Kennedy 1963 | SEARCH |
| 11 | Slowest ripple | `c_min = (4 g s / rho)^(1/4)`, `L = 2 pi sqrt(s / (rho g))` | `s` is surface tension, N/m. Water: 0.23 m/s, 1.7 cm. No steady ripples below `c_min` | Capillary wave papers | SEARCH |
| 12 | Shock line angle | `sin(b) = 1 / Fr` | Only for `Fr > 1`. `b` is measured from the flow direction | Shallow-water theory | RECALL |
| 13 | Hydraulic jump height | `h2 / h1 = 0.5 (sqrt(1 + 8 Fr1^2) - 1)` | Undular `Fr1` 1 to 1.7, weak to 2.5, oscillating to 4.5, steady to 9, strong above | NPTEL notes | SEARCH |
| 14 | Hydraulic jump loss | `dE = (h2 - h1)^3 / (4 h1 h2)`. Use it to drive foam. Length about `6 h2` | m of head | NPTEL notes | SEARCH (loss), RECALL (length) |
| 15 | Boils | Spacing `7.6 h`, period `7.6 h / U` | Scaling with `h` and `U` is SEARCH. The 7.6 is RECALL. Diameter 0.5 h (blog) to 0.9 h (sea), SEARCH | Jackson 1976 | Mixed |
| 16 | Bend cross-section | `dh/dr = K h / r`, so `h(r) = h_c (r / r_c)^K` | `K` about 3 to 6. Deeper at the outer bank | Odgaard 1981 | Linear in `h/r`: SEARCH. `K`: RECALL |
| 17 | Bend near-bed flow angle | `tan(d) = 7 h / r` to `11 h / r`, toward the inner bank | Too strong in sharp bends (SEARCH) | Engelund 1974, Rozovskii 1957 | Numbers RECALL |
| 18 | Pool spacing by channel type | 5 to 7 `W` pool-riffle; 1 to 4 `W` step-pool; under 1 `W` cascade; none for plane bed | Slope limits: about 0.015, 0.03, 0.065 (RECALL) | Montgomery & Buffington 1997 | SEARCH |
| 19 | Step size | `(H / L) / S` from 1 to 2; `H` about the largest stone | `H` step height, `L` step spacing, m. Below 5 to 7% slope the ratio exceeds 2 | Abrahams et al. 1995 | SEARCH |
| 20 | Where a chute turns white | `L_i = 9.719 k (sin a)^0.0796 F^0.713`, `F = q / sqrt(g sin(a) k^3)`, `k = H cos(a)` | m from the top. `a` is the bed angle. Good down to 14 degrees (SEARCH). For a smooth chute use 13.6 for 9.719 and the bed roughness for `k` | Chanson | RECALL |
| 21 | Where a fall breaks up | `L_b = K B Fr^2 / (1.14 Tu Fr^2)^0.82`; quick form `L_b = 6 q^0.32` | m. `B` and `Fr` at the lip. `K` 0.85, or 0.4 to 0.8 in another paper. `Tu` is turbulence, 0 to 1 | Castillo; Horeni | SEARCH |
| 22 | Fall speed with air drag | `v = vt sqrt(1 - exp(-2 g z / vt^2))` | `vt` about 9 m/s for 6 mm drops on Earth. Clumps fall faster | Standard physics | RECALL |
| 23 | Pure water absorption | 450 nm: 0.0092. 550 nm: 0.0565. 600 nm: 0.222. 650 nm: 0.340. 700 nm: 0.624 | 1/m. The minimum, 0.0044 at 418 nm, is SEARCH | Pope & Fry 1997 | RECALL |
| 24 | Brown water absorption | `a(w) = a440 exp(-Sc (w - 440))` | `w` in nm, `a` in 1/m, `Sc` 0.014 to 0.018 per nm | Brezonik et al. 2015 | SEARCH (`Sc`), RECALL (form) |
| 25 | Muddy water reflectance | `rho = m / (A + m / C)`, with `m = SPM - 1.47` | SPM in mg/L. At 670 nm `A = 373.79`, `C = 0.1747`. Clamp `m` at 0. At `m` = 100, `rho` = 0.106 | Nechad et al. 2010 | SEARCH, inverse DERIVED |
| 26 | How far you see in water | `y = 4.8 / c550` | m, sideways view of a black disc. `c` is beam attenuation, 1/m | Davies-Colley | SEARCH |
| 27 | Channel split angle in deltas | 70.4 +/- 2.6 degrees. Theory `2 pi / 5` = 72 | Channels then bend toward each other | Coffey & Shaw 2017 | SEARCH |
| 28 | Meander migration | `R1 = -R0 + 2.5 * avg(R0 upstream, weight exp(-2 Cf x / h))` | `R0` = local rate from `W / r`. `x` is distance upstream, m | Howard & Knutson 1984 | RECALL |
| 29 | Lake wind streaks | Spacing 2 to 300 m, wind above about 3 m/s, lines along the wind | Loch Ness example: about 10 m | Thorpe 2004, Leibovich 1983 | SEARCH |
| 30 | Caustic brightness | `I = area_before / area_after` | Per light-mesh triangle | Wallace | SEARCH |

### Two checks we did

- **Break-up length.** For `q` = 2 m2/s at critical depth (0.74 m, `Fr` = 1) with our assumed `Tu` = 0.02, row 21 gives about 14 m. The quick form gives 7.5 m. Treat break-up as a factor-of-two number and blend over that range.
- **Titan ripples.** With recalled methane values (surface tension 0.017 N/m, density 450 kg/m3, `g` 1.35 m/s2), row 11 gives 0.12 m/s and 3.3 cm. Row 9 makes standing waves about 7 times longer than on Earth at the same speed.

## 1. Rendering

No search summary gave a frame time in milliseconds or a hardware figure. Where an entry has no cost line, we saw nothing at all on cost.

**1. Yu, Neyret, Bruneton, Holzschuch 2009, Scalable real-time animation of rivers. SEARCH.**
- Gives: a steady speed field worked out from the banks, with small surface detail carried along in screen space. The stream function is blended from the distances to each bank (RECALL). Speed is then its curl, so water never crosses a bank.
- Cost: described as interactive.
- Missing: no evidence of falls, jumps or white water in what we saw.
- Take: the bank-based stream function. It is closed form and fits our no-simulation rule.

**2. Yu et al. 2011, Lagrangian texture advection. SEARCH.**
- Gives: texture patches that ride the flow, so the pattern keeps its spectrum while moving at the right speed.
- Cost: real time on very large scenes is claimed.
- Missing: patches need state from frame to frame (RECALL), which is awkward for a stateless shader.
- Take: the goal. Test our ripples for both correct speed and unchanged spectrum.

**3. Neyret, Praizelin 2001, Phenomenological simulation of brooks. SEARCH.**
- Gives: standing shock lines and ripples near stones and banks. It uses smooth, steady 2D flow (Laplace equation), finds the still pattern, then shakes it slightly.
- Cost: called real time.
- Missing: the authors exclude turbulent brooks and hydraulic jumps.
- Take: still wave patterns fixed to stones, with small wobble. Place them with rows 11 and 12.
- Note: the brief asked for "Rochet & Neyret". We found no such paper. This is the closest match.

**4. Vlachos 2010, Water flow in Portal 2. SEARCH.**
- Gives: a map of 2D flow vectors that distorts a normal map, plus a colour version for floating debris.
- Method (RECALL): two copies of the pattern, half a cycle apart. Each fades out just before it resets. A copy's weight is `1 - abs(1 - 2 phase)`, zero at its reset. Noise on the phase hides the pulse.
- Missing: it has no waves with physical speed, no slopes and no white water.
- Take: the two-phase blend for foam and debris. Keep the stretch per cycle small.

**5. van Hoesel 2011, Tiled directional flow. SEARCH.**
- Gives: the surface is cut into tiles. Each tile turns and scales the ripple pattern to its own flow, and neighbours are blended.
- Cost: blending overlapping tiles normally needs about 4 pattern samples per layer (RECALL).
- Missing: tiles can show where flow turns sharply.
- Take: use this for ripples, where stretching looks wrong. Use Vlachos for foam.

**6. Gonzalez-Ochoa, Uncharted water, 2012 and 2016 talks. SEARCH.**
- Gives: a flow shader and stacked "wave particles". The blend depends on how far the pattern has moved.
- Cost: a press article calls the effects cheap.
- Missing: the 2016 rapids maths did not appear in any summary.
- Take: drive the blend cycle by distance moved, not by time. Fast and slow water then stretch equally.

**7. Peytavie et al. 2019, Procedural riverscapes. SEARCH.**
- Gives: the closest match to our job. Bare terrain goes in, river paths and carved beds come out. The water surface is a tree of small flow shapes joined by blend operators. Cascade shapes go below sudden drops and calm shapes go in basins.
- Cost: real-time animation is claimed.
- Missing: shape counts and limits were not visible.
- Take: the rule-based layout. Slope and drop choose the shape, and a function of position and time draws it.

**8. Chentanez, Mueller 2010, Large bodies of water with small details. SEARCH.**
- Gives: height-field water that turns into spray, splash and foam particles where a height field fails, such as falls and breaking waves.
- Cost: real time on GPUs of 2010 with CUDA.
- Missing: it is a simulation, so we cannot use it directly.
- Take: the list of places that need a second layer: falls, breaking crests, splash zones.

**9. Tricard et al. 2019, Procedural phasor noise. SEARCH.**
- Gives: stripe noise with chosen direction and spacing, and even contrast. Sum many small wave kernels, take the phase, then feed it to any periodic profile.
- Cost: one public shader uses 400 loops per pixel (5 x 5 x 16). A corrected one uses 144 (3 x 3 x 16).
- Missing: phase defects appear as forks in the stripes (RECALL).
- Take: sharp-crested ripple trains and foam streaks. Bake or limit it to near water.

**10. Jeschke, Wojtan 2017 and Jeschke et al. 2018, wave packets and surface wavelets. SEARCH.**
- Gives: waves carried by packets or stored by direction and position. A 1D profile made once per frame can then be reused across the surface (RECALL).
- Cost: real time for "moderately challenging" scenes.
- Missing: both store state over time.
- Take: only the 1D profile idea. Sum the true wave speeds into one small texture, then sample it along each wave direction.

## 2. River hydraulics

**11. Leopold, Maddock 1953, USGS Professional Paper 252. SEARCH.**
- Gives: rows 1 and 2. The exponents must sum to 1.
- Missing: the scale factors vary by region.
- Take: width from drainage area with exponent 0.5. This sets the whole network.

**12. Parker et al. 2007, bankfull gravel rivers. SEARCH for the paper, RECALL for the numbers.**
- Gives: row 3, with gravity included.
- Missing: single-thread gravel rivers only. Not for sand, braids or bedrock.
- Take: row 3 for size, row 4 for other planets.

**13. Ferguson 2007, flow resistance. SEARCH.**
- Gives: row 5. It acts like Manning in deep flow and changes smoothly to rough shallow flow.
- Missing: large scatter between real streams.
- Take: row 5 as our single speed law. It needs only depth, slope and stone size.

**14. Jarrett 1984, high-gradient streams. SEARCH.**
- Gives: row 6, from 75 measurements on 21 Colorado streams.
- Missing: gravity is hidden in Manning's formula, so it is for Earth only. A later test gave R2 = 0.58.
- Take: a cross-check on row 5. Watch the feet.

**15. Jackson 1976, bursting in natural flows. SEARCH.**
- Gives: boils follow depth and outer speed, not bed-grain size.
- Missing: we could not confirm the 7.6. Boils are irregular in time.
- Take: row 15 with a random period per cell. Draw smooth domes with a ring of small ripples.

**16. Odgaard 1981 with Engelund 1974, bends. SEARCH.**
- Gives: the bed tilts across a bend in proportion to `h / r`.
- Missing: the straight-line rule fails in sharp bends.
- Take: rows 16 and 17. Clamp `h / r`. Shift the fastest line and the foam toward the outer bank.

**17. Kennedy 1963, antidunes and standing waves. SEARCH.**
- Gives: rows 9 and 10. Standing trains form when flow speed equals wave speed. Wikipedia gives breaking at height 1/7 of wavelength.
- Missing: the often-quoted lower limit of `Fr` = 0.84 is RECALL. The limit falls for short-crested waves.
- Take: standing wave trains below drops with height capped at `L / 7`. Let trains build, break and reset at random.

## 3. Rapids and falls

**18. Montgomery, Buffington 1997, mountain channel types. SEARCH.**
- Gives: seven reach types, including cascade, step-pool, plane bed, pool-riffle and dune-ripple. A reach should be at least 10 to 20 widths long.
- Missing: slope ranges overlap and vary by region.
- Take: slope as the switch between water looks. Blend across the limits.

**19. Chanson, aerated flow on chutes. SEARCH for the topic, RECALL for the main fit.**
- Gives: a clear stretch at the top, then white water where bed turbulence reaches the surface. Row 20 gives the distance.
- Missing: made for concrete spillways. Other fits disagree. Natural beds turn white sooner.
- Take: a smooth glassy lip, then a growing white fraction. Do not make whole chutes white.

**20. Castillo et al., falling nappe jets. SEARCH.**
- Gives: row 21. The base law for round jets is from Ervine et al. 1997.
- Missing: papers by the same group differ on `K`. Made for dam flows.
- Take: glassy sheet, then strands, then clumps, blended around `L_b`. Before drag matters, thickness is `q / sqrt(v0^2 + 2 g z)` (DERIVED from mass conservation).

## 4. Water colour

**21. Pope, Fry 1997, pure water. SEARCH.**
- Gives: row 23. NASA notes that an early table wrongly used older thesis values.
- Missing: we did not see the table itself. Scattering must be added separately.
- Take: absorption for red, green and blue, integrated over the display primaries. Do not pick three single wavelengths if a spectral bake is possible.

**22. Nechad et al. 2010, suspended matter. SEARCH, from a second paper's table.**
- Gives: row 25. Reflectance levels off as water gets muddier.
- Missing: only one wavelength seen. Made for coastal water, so river clay colour will differ.
- Take: the levelling-off shape for all three channels, with the mineral colour from the local rock.

**23. Brezonik et al. 2015, coloured dissolved matter. SEARCH.**
- Gives: row 24. The slope `Sc` changes little over time at one site.
- Other values: blackwater rivers in Borneo reach 70 to 210 per m at 350 nm (another paper, SEARCH). With `Sc` = 0.016 that is about 17 to 50 per m at 440 nm (DERIVED).
- Take: one number, `a440`, runs from clear to tea to black.

**Glacial flour.** No good optical paper found. A Swiss study calls it "low absorptive, highly scattering" (SEARCH). Model it as strong, nearly grey scattering plus pure-water absorption. That gives turquoise without painting it.

## 5. Deltas, braids and meanders

**24. Coffey, Shaw 2017, bifurcation angles. SEARCH.**
- Gives: row 27, measured in real deltas. A lab delta gave 68.3 +/- 8.7 degrees.
- Note: the brief named "Coffey & Rothman". The delta paper is by Coffey and Shaw. The 72-degree theory is by Devauchelle, Petroff, Seybold and Rothman (2012), who measured 71.9 +/- 0.8 degrees in Florida streams.
- Missing: many real splits only grow toward 72 degrees.
- Take: draw split angles from a spread around 70 degrees, then curve the arms inward.

**25. Howard, Knutson 1984, meander model. SEARCH for the paper, RECALL for the formula.**
- Gives: row 28 and neck cutoffs, which leave oxbow lakes.
- Missing: it steps through time, so it belongs in an offline bake.
- Take: run it at bake time. Keep old paths for scars and oxbows.

**Braids and delta shape.** Murray & Paola 1994 (SEARCH) says braiding needs only bedload and free banks, with sediment flux rising faster than linearly with flow. Syvitski & Saito 2007 (SEARCH) studied 51 deltas, but no formula was visible. Galloway's three classes (river, wave, tide) are RECALL.

## 6. Lakes, ice and other worlds

**26. Leibovich 1983 and Thorpe 2004, wind streaks. SEARCH.**
- Gives: row 29. Foam gathers in lines where surface water meets and sinks. The sinking speed is up to about 1% of wind speed.
- Missing: Leibovich says spacing is not settled.
- Take: several spacings at once, along the wind, with Y-shaped joins (RECALL). They hold foam and smooth water.

**27. Birch et al. 2023, rivers on Earth, Titan and Mars. SEARCH.**
- Gives: size laws with gravity and densities, tested on 491 Earth rivers. Titan rivers are wider and gentler for the same flow.
- Missing: we did not see the constants.
- Take: the trend, which agrees with row 4. Add the density terms once the paper can be opened.
- Stones: Huygens saw stones from 3 mm to 15 cm (ESA) or about 2 to 20 cm (JPL), both SEARCH.
- Threshold depth: `h S = theta (rho_s / rho - 1) D`, with `theta` about 0.045. Gravity cancels, so floods that move cobbles need similar depth-slope on Titan (RECALL law, DERIVED conclusion).

**River ice.** A CRREL guide describes pancakes as round, flat pieces with raised rims from repeated knocks (SEARCH). Ice grains are discs, 0.022 to 6 mm across (SEARCH). An ice cover stops growing upstream above roughly `Fr` 0.08 to 0.12 (RECALL). One 2022 paper has a jam-type boundary at 0.119 (SEARCH). Lake ice bubbles and cat's paws were not searched.

## 7. Optics

**28. Wallace, real-time caustics in WebGL. SEARCH.**
- Gives: row 30. A light mesh is bent at the surface and dropped on the bed. Screen derivatives of the old and new positions give the area ratio.
- Cost: it ran in a WebGL browser demo.
- Missing: folds need additive drawing. One mesh gives no colour spread.
- Take: the area ratio. For shallow streams, use the surface curvature directly: `I = 1 / abs(det(I2 + 0.25 h Hess(z)))`, where `I2` is the 2 x 2 identity. This is DERIVED for small slopes, overhead sun and refractive index 1.33. Clamp it, and fade it with depth and mud.

**Wet stones.** Lekner & Dorf 1988 (SEARCH) says light trapped under the water film causes the darkening, strongest for pale stones. A simple form is `wet = dry (1 - p) / (1 - p dry)` with `p = 1 - 1/n^2` = 0.44 (RECALL). A dry albedo of 0.30 becomes 0.19.

## Looked for, but not usable

- **Far Cry 5 water, GDC 2018.** Only the topic list was visible.
- **Thon & Ghazanfarpour.** The search did not find it.
- **Scheingross & Lamb 2016, plunge pools.** Found, with no usable formula visible. A US Bureau of Reclamation report gives about 6 mm as the typical drop in a broken jet (SEARCH).
- **Downstream fining.** `D = D0 exp(-a x)`. An Alpine Rhine study gives 0.005 to 0.018 per km for **weight** loss (SEARCH), so about a third of that for diameter.
- **Not searched:** Horizon, Red Dead 2, Ghost of Tsushima, film waterfalls, river plumes, Hjulstrom, Guardado & Sanchez-Crespo beyond one query.

## Main gaps

1. No GPU cost for any method. We must measure our own.
2. Nothing on how waterfalls are drawn in film or recent games.
3. Rows 2, 3, 12, 20, 22, 23 and 28 rest mainly on memory. Check rows 3, 23 and 28 first, because they set river size, water colour and river paths.

## Refused hosts

All failed because of this session's network settings, not a paywall or bot check. We did not try to get around it.

- Failed from both the shell and the fetch tool: artis.inrialpes.fr, www.cs.purdue.edu, www.advances.realtimerendering.com, core.ac.uk, pubs.usgs.gov, durham-repository.worktribe.com, hal.inria.fr, lamb.caltech.edu.
- Failed from the shell only: dro.dur.ac.uk.
- Failed from the fetch tool only: omlc.org, fs.usda.gov, catlikecoding.com, www.upct.es.

After these we stopped trying new hosts. Allowing them in the environment settings would let someone raise the labels.

## URLs

Links as given by the search. None was opened.

1. https://hal.archives-ouvertes.fr/inria-00345903
2. https://hal.archives-ouvertes.fr/LJK/inria-00355827v5 (2009 version)
3. https://core.ac.uk/download/50039176.pdf
4. https://www.advances.realtimerendering.com/s2010/Vlachos-Waterflow(SIGGRAPH%202010%20Advanced%20RealTime%20Rendering%20Course).pdf
5. https://history.siggraph.org/?p=129661
6. https://www.slideshare.net/slideshow/water-technologyofunchartedgdc2012/12977478 and https://history.siggraph.org/?p=140173
7. https://www.cs.purdue.edu/homes/bbenes/papers/Peytavie19CGF.pdf
8. https://matthias-research.github.io/pages/publications/hfFluid.pdf
9. https://www.doi.org/10.1145/3306346.3322990 and https://blog.runevision.com/2026/01/ (loop counts)
10. https://history.siggraph.org/?p=102417 and https://pub.ista.ac.at/group_wojtan/projects/2018_Jeschke_WaterSurfaceWavelets/WaterSurfaceWavelets.pdf
11. https://pubs.usgs.gov/publication/pp252
12. https://planetarygeoscience.uchicago.edu/doc/Parker_et_al_2007.pdf
13. https://dro.dur.ac.uk/4448 and https://durham-repository.worktribe.com/OutputFile/1268455
14. https://ascelibrary.com/doi/10.1061/%28ASCE%290733-9429%281984%29110%3A11%281519%29
15. https://www.doi.org/10.1017/S0022112076002243
16. https://ascelibrary.com/doi/10.1061/JYCEAJ.0005784
17. https://data-ww3.ifremer.fr/BIB/Kennedy_JFM1963.pdf
18. https://fs.usda.gov/rm/boise/publications/watershed/rmrs_1997_montomeryr001.pdf
19. https://core.ac.uk/download/15011276.pdf
20. https://core.ac.uk/download/190331957.pdf
21. https://omlc.org/spectra/water/abs/pope97.html
22. https://bg.copernicus.org/articles/15/4065/2018/bg-15-4065-2018-t02.pdf (table quoting Nechad)
23. https://erc.cals.wisc.edu/lakesuperiorreserve/files/2018/02/Brezonik2015RSE.pdf
24. https://scholarworks.uark.edu/etd/1890 and https://pmc.ncbi.nlm.nih.gov/articles/PMC3529043
25. https://scilit.com/publications/977b499a1749f5cc4e672ba3b1097b72
26. https://data-ww3.ifremer.fr/BIB/Thorpe_ARFM2004.pdf and https://ftp.soest.hawaii.edu/kelvin/OCN665/OCN665_full/papers/leibovich_arfm_1983.pdf
27. https://pmc.ncbi.nlm.nih.gov/articles/PMC10629578
28. https://medium.com/@evanwallace/rendering-realtime-caustics-in-webgl-2a99a29a0b2c

Supporting pages:
- Capillary waves: https://arxiv.org/pdf/cond-mat/9909148
- Hydraulic jump: https://archive.nptel.ac.in/content/storage2/courses/105106114/pdfs/Unit28/28_2.pdf
- Velocity ratio: https://core.ac.uk/download/222886468.pdf
- Step-pools: https://flore.unifi.it/bitstream/2158/256208/1/ESP1590.pdf
- Black disc: https://www.waikatoregion.govt.nz/assets/WRC/WRC-2019/TR201513R.pdf
- Wet surfaces: https://www.wgtn.ac.nz/scps/staff/pdf/darkerwhenwet.pdf
- Braiding: https://www.nature.com/articles/371054a0
- Deltas: https://vivo.colorado.edu/display/pubid_33046
- River ice: https://dee.nebraska.gov/sites/default/files/floodplain/IceJam/CRREL_River_Ice_Guide.pdf
- Mars width scaling: https://arxiv.org/pdf/1411.5144
- Huygens stones: https://www.jpl.nasa.gov/news/rock-and-roll-titans-gem-tumbler/
