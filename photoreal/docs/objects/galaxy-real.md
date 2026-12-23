# Galaxies that look like photographs, seen from outside

Branch `cloud/galaxy-real`, from `backup/universe` as it stood on 23 December 2026. Pictures: `cloud/galaxy-real-images`.

## For the owner, one page

**What was wrong, and why**

| What you saw | Cause found | Change |
|---|---|---|
| Young stars as round, soft, equal balls | The star map gave one galaxy a quarter of its memory and spread it over a box twice as wide as the disc: 67 pc cells, so no knot could be smaller than 110 pc. All groups were born 20 pc wide, in round heaps of 27 | One galaxy has the whole map: 20 pc cells, same memory, same single read. Groups are born in nests within nests (dimension 1.24 measured in our own list), sized by their mass, the brightest in uneven parts |
| Sharp thin spindles of dust | Two causes. The turbulent field peaked on lines from 350 to 44 pc. And the gas map had almost no contrast above 500 pc, so that field was all there was to see | The coarsest band peaks on surfaces again (`GAMER_SHEETS`); finer bands keep today's lines. Gas columns vary by .8 (ln) between .5 and 8 kpc instead of .22, along bent, sheared lanes |
| Bar as a flat lozenge | It held 35 % of the light outside the bulge, in one box-shaped part | A quarter at most, as a thin bar plus a round lens; few young stars beside it |
| No nuclear ring | Gas a bar drives in was put in a 100 pc heap at the centre | A ring at .12 bar lengths, where the dust lanes now end |
| Even arms | Every arm had the same strength and width everywhere | Strength, width, gaps and end drawn for each arm along its length (`asymmetry`: 0 none, 1 normal, 2 double), shared by gas, dust, births and old stars |
| Hydrogen regions as alike pink worms | They had their own list, not tied to the young groups | They are the gas of the youngest groups: size from light (L as D cubed), many small and few giant, filled when young, broken shells later |
| Smooth milk between the arms | Nothing was put there | Stars of 100 Myr to 1 Gyr keep the patches of the gas they were born in |
| Thin, even lane edge-on | Clouds all lay on one plane | .6 of the layer's height is displacement of whole patches; dust above the plane is drawn out upwards |
| Upright pale bands near the ends of the disc | The map knows no heights, so each young group stood as a column through the layer | The map is read no finer than the layer is thick across the ray |

**Is it good enough?** Not yet by the rule in LOOK.md. Blind judges gave 3, then 4 (barred), 5 (tilted), 2 (edge-on) out of 10; later scores are in section 4.

**Three things to know before using this**
1. **No real photograph was seen.** The network settings of this environment refuse every image host. The 25 photographs are not collected and nothing was measured on them. Checks are against published numbers only, and those came from search extracts, since arXiv is blocked too.
2. **The pictures are not engine frames.** They come from a CPU march of the engine's own maps and tables (`tools/galaxy-real/preview.py`). On software WebGPU the engine, *untouched*, leaves blocks without light (section 6). The shaders hold the same laws and pass validation, but **no real graphics card has drawn them**.
3. The young stars, regions and gas of **the Milky Way** scene keep their measured layers, but its gas contrast, mottling and top dust band change with the shared laws. Its calibrated tests must be looked at before landing (section 5).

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
| Torn layer, stretched heights | `disc-structure.ts RIPPLE`, `field.ts dustRise`, `dust_point` | filaments at .4 to 2 kpc (extract); form assumed |

All 60 sources with links, what was read of each, and the numbers: `galaxy-real-sources.md`. Many of its samples are mixed: they may hold galaxies on the never-list and cannot be split without their tables. None of those galaxies was opened, named as a target or fitted.

The asymmetry model of `backup/asymmetry` was not merged. Its idea (hidden causes drawn first, read by every part) is in `arm-state.ts`, for arms only. Lopsided discs, warps by class, bars off the centre and forks from that branch are **not** ported.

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
