# Galaxies that look like photographs, seen from outside

Branch `cloud/galaxy-real`, from `backup/universe` as it stood on 23 December 2026. Pictures: `cloud/galaxy-real-images`.

## For the owner, one page

**What was wrong, and why**

| What you saw | Cause found | Change |
|---|---|---|
| Young stars as round, soft, equal balls | The star map gave one galaxy a quarter of its memory and spread it over a box twice as wide as the disc: 67 pc cells, so no knot could be smaller than 110 pc. All groups were born 20 pc wide, in round heaps of 27 | One galaxy has the whole map: 20 pc cells, same memory, same single read. Groups are born in nests within nests (dimension 1.31 measured in our own list), sized by their mass, the brightest in uneven parts |
| Sharp thin spindles of dust | Two causes. The turbulent field peaked on lines from 350 to 44 pc. And the gas map had almost no contrast above 500 pc, so that field was all there was to see | The coarsest band peaks on surfaces again (`GAMER_SHEETS`); finer bands keep today's lines. Gas columns vary by .8 (ln) between .5 and 8 kpc instead of .22, along bent, sheared lanes |
| Bar as a flat lozenge | It held 35 % of the light outside the bulge, in one box-shaped part | A quarter of the disc's light, as a thin bar plus a round lens; few young stars beside it. Its dust lanes thin out towards its ends and turn back into the arms that feed them |
| No nuclear ring | Gas a bar drives in was put in a 100 pc heap at the centre | A ring at .12 bar lengths, where the dust lanes now end |
| Even arms | Every arm had the same strength and width everywhere | Strength, width, gaps and end drawn for each arm along its length (`asymmetry`: 0 none, 1 normal, 2 double), shared by gas, dust, births and old stars |
| Hydrogen regions as alike pink worms | They had their own list, not tied to the young groups | They are the gas of the youngest groups: size from light (L as D cubed), many small and few giant, filled when young, broken shells later |
| Smooth milk between the arms | Nothing was put there | Stars of 100 Myr to 1 Gyr lie in soft sheared clouds (the gas's noise without its ridges and bends: with them the outer disc looked combed) |
| Thin, even lane edge-on | Clouds all lay on one plane | .6 of the layer's height is displacement of whole patches; dust above the plane is drawn out upwards |
| Upright pale bands near the ends of the disc | The map knows no heights, so each young group stood as a column through the layer | The map is read no finer than the layer is thick across the ray |

**Is it good enough?** Not yet by the rule in LOOK.md. No judge took any picture for a photograph. Scores rose from 3 to 5.5 (barred), 2 to 3.5 (edge-on, the weakest), 5 to 5.5 (tilted), 5 to 6 (flocculent), 3 to 4 (lenticular) and 4 to 6.5 (elliptical); all are in section 4.

**Three things to know before using this**
1. **No real photograph was seen.** The network settings of this environment refuse every image host. The 25 photographs are not collected and nothing was measured on them. Checks are against published numbers only, and those came from search extracts, since arXiv is blocked too.
2. **The pictures are not engine frames.** They come from a CPU march of the engine's own maps and tables (`tools/galaxy-real/preview.py`). On software WebGPU the engine, *untouched*, leaves blocks without light (section 6). The shaders hold the same laws and pass validation, but **no real graphics card has drawn them**.
3. The young stars, regions and gas of **the Milky Way** scene keep their measured layers, its own gas contrast, today's dust lines, a flat layer, even arms and full clusters. What does change there: bar and lens, the depth of the old stars' arms, the mottling, the nests of young groups and the globular clusters' light. Its tests pass, but nobody has looked at it.

## 1. The laws

| Law | Where | From |
|---|---|---|
| Arm strength and width along the arm | `physics/gas/arm-state.ts` | arm to arm .14 to .24 in ln (search extract); along the arm assumed |
| Depth of the old stars' arms `.463 s^3` | `stellar-volume.ts armDepth` | 1.32 in the Milky Way at s = .62; .81 mag in I, mean of large samples (extract) |
| Kiloparsec structure, bent by streaming | `physics/gas/disc-structure.ts`, `disc-structure.wgsl` (one definition for gas maps and star map) | column slope -2.3; bending assumed |
| Surfaces in the top turbulent band | `gamer.ts GAMER_SHEETS`, normalised exactly as before | the older form of this engine |
| Nests of young groups: 3 to a nest, sizes falling by 2.08 | `physics/young-stars.ts` | dimension 1.5 +- .15 (extract) |
| Births as gas to the power 1.4; no rich complexes in thin gas | same | Kennicutt 1998, PRIOR; limits assumed |
| Regions `L = 10^37.1 (D / 30 pc)^3.04` | `subsystems/hii-nebulae.ts` | M51 (extract of an abstract) |
| Bar and lens | `physics/stellar-bar.ts`, `stellar-field.wgsl` | outline and profile Gadotti 2011; lens PRIOR |
| Nuclear ring | `physics/gas/profiles.ts` | up to a quarter of the bar (extract); share and width assumed |
| Mottling, levelled round every ring | `physics/stellar-disc.ts`, `stellar-source.wgsl` | assumed |
| Bar lanes turn into the arms past .7 of the bar | `gas-field.ts BAR_TURN` | seen in simulations and photographs [PRIOR]; angle assumed |
| Globular clusters: .0068 of a galaxy's whole light, not of its disc's | `scene/populations.ts` | specific frequency, Harris & van den Bergh 1981 [PRIOR]; ellipticals had six times too little |
| Torn layer, stretched heights | `disc-structure.ts RIPPLE`, `field.ts dustRise`, `dust_point` | filaments at .4 to 2 kpc (extract); form assumed |

All 60 sources with links, what was read of each, and the numbers: `galaxy-real-sources.md`. Many of its samples are mixed: they may hold galaxies on the never-list and cannot be split without their tables. None of those galaxies was opened, named as a target or fitted.

The asymmetry model of `backup/asymmetry` was not merged. Its idea (hidden causes drawn first, read by every part) is in `arm-state.ts`, for arms only, and its effect at 0, 1 and 2 is small (`asymmetry.png`). Lopsided discs, warps by class, bars off the centre and forks from that branch are **not** ported.

## 2. How a picture is taken

`tools/galaxy-real/develop.py`: Hubble (4 m2, .085 arcsec, sky and read noise) or an 8 m telescope with .75 arcsec seeing, at 20 Mpc, 40 minutes in each of F814W, F555W, F435W, with F658N added to red. Stars are finite in number: each pixel's light is drawn with the scatter of its population. Field stars and far galaxies follow counts at high latitude [PRIOR]. Each filter has its own asinh curve and is then coloured, as observatories do.

## 3. Cost

Counts, not timings. At 3024 x 1890.

| Change | Per march sample | Per galaxy, once | Memory |
|---|---|---|---|
| Star map 2048 squared in one layer, over .6 of the box | same one read | 4.2 M texels instead of 1.0 M, each 12 noise reads more | same 45 MB for one galaxy; several keep 1024 squared x 4 |
| Star map width by the ray's slant | 1 normalise, 2 dots, only within the young layer | - | - |
| Heights stretched | 1 compare; 1 log beyond 160 pc | - | - |
| Surface top band | none (same octaves) | - | same table |
| Bar and lens | 4 exp2 and 2 pow more, inside the bar only | - | - |
| Bent structure, uneven arms | - | 4 noise reads a gas map texel (2 for the bend, 2 for the bend of the torn layer) plus 10 for that layer, x 262 144 | 2 floats an arm a ring |
| Groups in parts | - | 1500 groups become 18 000 rows | about .5 MB on the CPU |

No step was added to the march. The bake of the star map is about 13 times today's; it runs once per galaxy and was not timed.

## 4. Rounds

Each judge was a fresh reader of the pictures only, not told what had changed. They work from memory of real photographs, so their scores rank our pictures and faults; they are not a measurement.

| Round | Change | Barred | Edge-on | Tilted | Flocculent | Lenticular | Elliptical |
|---|---|---|---|---|---|---|---|
| 0 | the live engine's own tables | not judged | | | | | |
| 1-5 | bar and lens, uneven arms, nests, regions, telescope | 3 | | | | | |
| 6-8 | arm contrast, gas spread, layer width by slant | 4 | 2 | 5 | | | |
| 9 | surfaces in the top band, torn layer, nuclear ring | not judged | | | | | |
| 10 | lanes turn into the arms, small nests in thin gas, knots at their own depth in the dust | 5 | 4 | 6 | 5 | 3 | 4 |
| 11 | globulars, cores without a clipped rim, finer star clouds | 5 | 3 | 6 | 5 | 4 | 6 |
| 12 | star clouds without threads, edge-on at 89.6 degrees | 5.5 | 3.5 | 5.5 | 6 | 4 | 6.5 |

The owner asked for eight rounds on the barred spiral and four on each other type. The barred one had twelve; the others had at least four pictures each, but only two or three of those were judged.

Measured on the barred galaxy before any telescope, against published means (extracts):

| | Arm contrast I / V / B, mag | B-I (AB) at 0, 1, 2, 3 scale lengths |
|---|---|---|
| Published mean (scatter .3 to .5) | .81 / - / .93 | not found at these radii |
| Round 0, live tables | .45 / .52 / .60 | not kept |
| Round 6 | .40 / .58 / .68 | - |
| Round 7 | .47 / .60 / .77 | 1.76, 1.29, 1.02, .94 |
| Round 12, barred | .49 / .57 / .70 | 1.68, 1.26, .99, .95 |
| Round 12, tilted spiral | .50 / .65 / .72 | 1.65, 1.14, 1.05, 1.02 |
| Round 12, flocculent | .19 / .21 / .26 | 1.53, 1.13, 1.02, 1.05 |

The arms are still weaker than the mean, most in I, inside the published scatter. Light over its own blur in the barred disc (rms, B, 1.2 to 3 scale lengths): .06 at 32 pc, .07 at 130 pc, .08 at 520 pc, .11 at 2 kpc. No photograph was measured to hold this against. Pitch scatter, bar profile, bulge shape, lane thickness and region counts were not put in this table.

## 5. Tests

`tests/unit/galaxy-shape.test.ts` holds the CPU and shader forms together (constants, one definition for the structure, unit integrals, ring levels) and checks the dimension of the nests, whole shares of light and the size law. Shaders: 77 files validate. The whole unit suite passes on the last code: 1369 passed, 3 skipped.

Tests changed on purpose, with the reason in each: catalogue hashes of gas discs and ellipticals; disc lengths of M31, the LMC, NGC 4565 and M106, 5 % longer and nearer the measured ones; M106 dust mass within 2 % instead of 1; molecular arm contrast up to 9.5 instead of 8; births on dense gas must beat chance by half (stricter), chance itself up to .45; the dust's length against the stars' over four seeds instead of one; small edits converge over two halvings, since an edit may move a whole birth complex.

## 6. The fault in software WebGPU

Drawn by SwiftShader, the live engine **without any change of ours** leaves blocks of pixels without light, each colour on its own, worst in I. It is the same with dust off, without hydrogen regions, and with the march in one kernel instead of split ones. A run with markers in the shader for the first bad number did not finish in 50 minutes. So the cause is not known, and it may or may not show on a graphics card. This is the first thing to look at on one. `tools/galaxy-real/shoot.mjs` takes the pictures.

## 7. What still gives each picture away

- **All:** few background galaxies with a visible shape; foreground stars all with the same spikes; hydrogen regions without shells or loops that can be seen.
- **Barred:** the two bar lanes are single ropes with few feathers; the ring round the nucleus is too neat; no young knots in it.
- **Edge-on:** the darkest part of the lane is bluish where it should be brown to black; no filaments stand far out of the plane; the disc above the lane is a smooth blur.
- **Tilted:** star formation ends abruptly along an arm; single dust slashes with no lane they belong to.
- **Flocculent:** knots are scattered like confetti rather than joined in arm pieces.
- **Lenticular:** no clear step from bulge to disc, no small dust ring; a lone patch of blue stars far out.
- **21 cm:** the bar lanes shine, though bars are poor in atomic gas: the lane law does not yet turn it into molecules.
- **Elliptical:** exactly even light; its clusters stop too soon outwards.

## 8. What must still be built

1. Draw this branch on a graphics card, look, and time it. Nothing here has been timed.
2. Collect the 25 photographs. `tools/galaxy-real/photos` has the list (never-list checked by name and position), a downloader and the measuring code with tests; it needs a network that allows the image hosts.
3. The grain of unresolved stars exists in the picture tool only. The engine needs it as noise in the star map's light, scaled by distance.
4. Far galaxies in the engine: the tool draws the counts of a stated exposure; the engine's own field was not changed.
5. Feathers and feeding knots on bar lanes; dust thrown above the plane by the superbubbles that already exist; globular clusters for spirals (their setting is 0 in the presets).
6. The rest of `backup/asymmetry`: lopsided discs, off-centre bars, forks.

## Choices made alone

- The preview exists because engine frames could not be trusted. It reads the engine's own tables but scatters light only as a weaker extinction (.7) and leaves named clouds out.
- The exposure level comes from the galaxy; the stretch is deeper for the elliptical and shallower for the edge-on disc, as observatories choose per picture. No field star brighter than 17 mag is drawn.
- The edge-on picture is taken at 89.6 degrees: at 88 the near half of the disc shines over the lane, as it does in real ones.
- Surfaces are back for the coarsest dust band only, and only outside the Milky Way. `backup/universe` did not move during this work.
- Far-infrared and 21 cm pictures of the barred galaxy are shown sharp and at a 6 arcsec beam; ultraviolet and near infrared at .3 arcsec, sharper than the surveys whose filters they use.
