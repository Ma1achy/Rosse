# The sea and the wind

23 Dec 2026. Sources: `ocean-rendering-review.md`. Code: `photoreal/tools/objects/planet-ocean/` and `planet-wind/`. Pictures: branch `cloud/planet-ocean-images`. Labels as in `COMMON.md`; OURS marks a choice of our own.

**Limit of this round.** The network refused every paper host and every photograph site. No photograph was opened, so the pictures were judged against written descriptions and memory only. Someone must put them beside real photographs.

## 1. In short

1. **One wind** for the planet: a function of place, height and time that sea, cloud, dust, snow and plants all read.
2. **Waves from a spectrum.** Five Fourier tiles hold about 160,000 waves in all, each tile its own range of sizes. The old sea had 90. At the cheaper 256² size it is about 40,000.
3. **No repeat.** Every place reads three patches of the tile, each with its own offset, mirror and turn toward the local wind.
4. **Foam** is born where the surface folds and fades while it stays on its water. A nine-second window is enough to rebuild it at any time.
5. **Light** is the same from a boat to orbit within 6 %: what a pixel cannot show becomes roughness, not a loss.

## 2. Why the old sea repeated, and proof that it is gone

`waves()` in `planet-surfaces/sea.ts` adds 90 endless plane waves, one per slice of wavelength. At any one size only a few straight crests cross, so they form a lattice, and sums of few waves come back nearly in step.

A strip 8.2 km long and 0.5 km wide, seen from straight above at 1 m a pixel, was compared with itself shifted along (`repeat.ts`). Shifts from 500 m to 6.1 km count.

| Sea | Highest match | At | Rms of all matches |
|---|---|---|---|
| Old, 90 waves | **0.46** | 2362 m | 0.125 |
| Old recipe with 900 waves | 0.22 | 5128 m | 0.049 |
| New tiles laid side by side, no patches | **0.58** | 3118 m | 0.059 |
| New, with patches | **0.025** | noise | 0.005 |

So more plane waves alone does not cure it, and neither do odd tile sizes alone: from a plane only the longest band is left, and it shows its own tile. The patches cure it. The 900-wave row was drawn at a 4 m footprint.

## 3. The wind (`planet-wind`)

| Scale | How | State |
|---|---|---|
| Belts, lows, highs, cold fronts, hurricanes | seeded systems with fixed lives over a moving stream function at four sizes; or stored climate maps (`MapWeather`) | statistical |
| Gust fronts | cold pools under showers: a ring with a sharp, lobed edge | OURS |
| Gusts, 4 octaves and finer | curl of seeded noise, strength from Kaimal's spectrum, carried by the wind | tested |
| Near land | one-layer solve that keeps mass, wakes, faster crests, sea breeze | approximate |
| Height | logarithmic with stability, flat above a tenth of the mixed layer | standard |

Each gust patch keeps one direction and one speed for its whole life, so nothing is sheared without end and no history is needed. Two generations overlap with squared weights that sum to one.

**Beside Earth** (`measure.ts`; measured values PRIOR)

| | Ours | Measured |
|---|---|---|
| Mean 10 m wind over sea | 6.75 m/s | 6.6 |
| Weibull shape | 1.8 | about 2 |
| Trades at 15 degrees, eastward | -6.9 m/s | -6 |
| Westerlies at 45 degrees | 6.7 m/s | 5 to 7 |
| Gust rms along the wind over friction speed | 3.2, with the slow rolls | 2.2 to 2.5 near neutral, more when heated |
| Slope of the gust spectrum, 500 to 50 m | -1.79 | -1.67 |
| Power-law exponent, 10 to 100 m | 0.08 | 0.10 to 0.11 |

Divergence: none along the ground from gusts; with vertical motion switched on, none in three dimensions (tests). Weather does converge into lows and showers near the ground, as air there rises.

Weak: north and south alike; no seasons; monsoons only through climate maps; islands' wakes are straight.

## 4. Waves

**Spectrum** (`spectrum.ts`). Elfouhaily's form, made dimensionless so gravity and surface tension can change; TMA factor for depth; fetch and duration set the age of the sea; no growth below about 1 to 2 m/s. Swell is a separate narrow band with its own direction. Tests: grown height 0.19 to 0.29 U²/g; slope variance within 28 % of Cox and Munk from 4 to 14 m/s; height at short fetch within 30 % of the JONSWAP growth law. We use cos²ˢ spreading, never wider than Cox and Munk's ratio asks. Donelan-Banner is the review's advice for later.

**Tiles** (`field.ts`). Each holds one range of wavelengths, cut sharply, 16 of its longest waves across (8 at 256²), lengths scaled to the peak. Stored: height, two shifts, two slopes, three stretches, three slope products, with mip levels.

**Patches.** A triangle lattice, 3.6 of the band's longest waves apart. Weights are divided by the root of their summed squares; for Gaussian waves that keeps both histogram and variance exactly. The turn follows the local wind at each corner, swell follows its own direction.
- *Left out:* the gradient of the weights in the slopes. For the longest waves it is about 1 / (2 pi x 3.6), 4 to 5 % of their slope (DERIVED).

**Local strength.** Each band has a table of strength against wind. Short bands follow every gust, long ones only the slow wind. This makes cat's paws, gust fronts and island shadows with no extra pattern.
- *Approximate:* the peak wavelength is set once per region. Across a hurricane, tiles for two or three sea states with the same random numbers should be mixed.

**Slicks.** Natural film damps short waves in streaks while the wind is under 6 m/s. OURS, seeded.

## 5. Foam and spray

- One number per place, `G = max over ages of (-J - age x rate)`, where J is the stretch of the surface by waves over about 1 m. Stepping frame by frame and rebuilding from the last 9 s give the same number.
- Foam lies where G passes a level read from G's own distribution, so the cover follows Monahan and O'Muircheartaigh's law for the local wind. Near the eye, cover comes out between 0.6 and 1.7 times the law (`measure-foam.ts`), mostly too much at middle distances.
- That law passes 100 % near 39 m/s. We bend it so it never passes 60 % (OURS); the review suggests 4 % with streaks and spray on top. In strong wind foam gathers in rows along the wind.
- Reflectance 0.25 for old foam to 0.60 for fresh, before texture. Measured life average is 0.22, fresh about 0.5 (SECONDHAND), so ours is on the bright side.
- Spray above 14 m/s: a scattering layer, thicker behind breaking crests, streaked along the wind. Density is tuned by eye.

## 6. Surf, ice, islands

- **Surf** (`surf.ts`). Speed, turning and height come from linear theory; breaking starts where height reaches 0.86 of the depth. The curling front is a drawn curve, the bore and the wash on the sand follow the same clock. Each wave has its own height and its own breaking place along the shore. Sand darkens and shines while wet.
- **Ice** (`ice.ts`). Floes in three sizes, ridges, leads; short waves die between them.
- **Islands** (`isles.ts`) are stand-ins for `planet-land`, enough to throw a wind shadow.

## 7. Light

Fresnel over the slopes too fine to draw (three nodes along the view), glitter from the exact slope spread plus the drawn slopes, light out of the water from absorption and scattering by pigment and silt, light through back-lit crests (approximate), foam, then haze.

**Same light at every distance** (`distance.ts`, wind 8 m/s, no air in front, over the 60 m value)

| Height | 240 m | 1 km | 4 km | 64 km |
|---|---|---|---|---|
| In the glitter | 0.97 | 1.02 | 1.00 | 0.99 |
| Beside it | 0.96 | 1.01 | 1.02 | 1.06 |

**Sky and cloud here are stand-ins** (`sky.ts`). `planet-air` and `planet-clouds` own them. The sea needs from them: a dome of sky light with blur levels, the sun's share through cloud by place, and haze by distance.

Not done: seeing from under water, internal waves, ship wakes, waves bending round islands, lava as a liquid, tides and currents.

## 8. Target list, judged in our own pictures

| Feature | Shown |
|---|---|
| Cloud images drawn out in calm water; swell under glass | yes, `calm-boat` |
| Slicks with sharp edges beside ruffled water | yes, `calm-cliff`, `orbit` |
| Gust front as a dark edge | yes, `gust-front` |
| Short crests in groups, no lattice | yes, `breeze-*`, `strip` |
| Swell seen through a crossing wind sea | faint, `cross` |
| Fresh white patch, duller lace behind | partly; lace is too even |
| Foam streaks along the wind | yes in the hurricane, hinted at in the gale |
| Spindrift from crests | weak: drifting haze behind crests, not torn sheets |
| White-out in a hurricane | no: too clear, too dark |
| Green light through crests | yes in `surf`, weak elsewhere |
| Glitter: sparks near, smooth band far | yes, `sunset`, `breeze-plane` |
| Surf: turning crests, bores, wash, wet sand | yes, `surf`; the curl is hardly visible |
| Glint from orbit with island shadows | yes, `orbit` |
| Rows of foam, internal waves, ship wakes | no |

## 9. What we must build

Paths under `photoreal/src/`. Costs are operation counts, not timings.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Wind maps | `planet-wind`, CPU | upload; globe and nested pages | record, seed, climate | globe 6 x 128² x 8 B = 0.8 MB; 3 pages of 256² x 8 B = 1.6 MB | CPU worker: some 30 systems and up to 64 noise reads a texel; refresh a page every few seconds | always | land heights | globe only / pages |
| Spectrum tiles | none | compute passes for start values, time step, Fourier transform, mips | wind, fetch, depth, seed | 5 x 512² x 24 B x 1.33 = 42 MB; 256²: 10 MB | 5 bands x 4 transforms of 512²: about 470 M flops a frame; 256²: 105 M | under some 50 km | wind | 5 at 256² / 5 at 512² |
| Patch reading | none | WGSL function | tiles, wind | - | a band: 3 patches x 2 maps = 6 filtered reads; 5 bands: 30 reads a sample | wherever a band is wider than a pixel | tiles | patches on the two longest bands only, 18 reads / all |
| Surface | the hard surface chosen in `planet-surfaces.md` | the sea as a height page near the camera that is redrawn each frame; the ray meets it like land | tiles, surf, bed | 3 pages of 512² x 8 B = 6 MB | 0.8 M texels x 30 reads = 24 M reads a frame | under some 5 km; beyond it a smooth sphere with slopes | surface pages | 256² pages / 512² |
| Foam pages | none | one pass a frame on 3 nested pages that follow the camera; rebuild after a jump from 11 steps | tiles | 3 x 512² x 2 B = 1.6 MB | 0.8 M texels x 18 reads | under some 6 km, wind above 3.5 m/s | tiles | law as a mean only / pages |
| Sea light | none | mirror over fine slopes, glitter, water colour, crest light, foam | dome, sun share, haze | tables 4 kB | one sample: 30 tile reads, 1 to 3 dome reads, about 400 operations | every sea pixel | sky | one node / three |
| Surf | none | closed form in the surface and light passes; per-shore record | bed, swell | 512 x 4 floats a shore | 4 waves x about 60 operations + 12 noise reads | under some 2 km from a beach | `planet-land` coasts | foam lines only / curl |
| Spray | one march, volume primitives | a layer primitive with foam below as its source | wind, foam | - | 9 steps a pixel | wind above 14 m/s | foam pages | even haze / streaked |
| Point and phase curve | none | mean colour with glint against phase | record | 256 B | 1 read | under 20 px | light | table |

No second tree and no separate renderer. The only new thing on the surface is a page that is redrawn each frame.

**One frame at 3024 x 1890, sea over 60 % of it** (3.4 M pixels, one sample each): 103 M filtered tile reads, 3.4 to 10 M dome reads, plus 24 M for the height pages, 15 M for foam and 470 M flops for the transforms. The biggest item is patch reading. Cuts, in order: patches on two bands only (minus 40 %); skip bands finer than a pixel (at 1 km only two are left); light at half rate beyond 2 km.

**Settings** (`--tier`), breeze from a boat, `tiers.png`:

| Setting | Tiles | Light samples a pixel, up to | Mirror nodes | Mesh points | Beside the reference |
|---|---|---|---|---|---|
| 0 reference | 512² | 6 | 3 | 1 | - |
| 1 default | 512² | 3 | 3 | 0.4 | same waves; mean difference 0.3 of 255 after a 16 px blur, nothing to see even raised 30 times |
| 2 cheap | 256² | 1 | 2 | 0.17 | other waves from the same spectrum; 4 % brighter, 6 % more contrast, less fine texture near the eye |

The comparison is of stills. The clips show motion at the default setting only.

**CPU cost here** (4 threads of a shared server, 1600 x 900 with 4 samples a pixel): waves 0.6 s, foam 1 s a step, mesh 12 s, light 28 s; wind pages 1.2 s.

**Twenty planets near.** Tiles are needed only for the sea below 50 km; the others use the wind globe and slope spread, 0.8 MB each.

**Build order.** 1. Wind globe and slope-only sea from orbit. 2. Tiles, patches and light without shape. 3. Height pages, so crests hide troughs. 4. Foam pages. 5. Surf with real coasts. 6. Spray, ice, other liquids.

## 10. Exact and approximate

Exact: dispersion, Fourier sum, variance kept by patches, Fresnel, glitter for Gaussian slopes. Approximate: everything about foam, spray, the breaking curve, ice, light through crests, facets hidden behind others at grazing angles. RGB is used after the spectral tables for sky and water.

## 11. What still gives it away, and the next pass

1. **Nothing was compared with a photograph.** Do that first.
2. The stand-in clouds look like flat scraps. Use `planet-clouds`.
3. Hurricane: sea and air should turn white; spray needs torn sheets, foam should be brighter against the water.
4. Fine ripples near the eye look a little like wire in strong wind. Try Donelan-Banner spreading and let long waves modulate short ones.
5. Whitecaps start as patches on the crest. A real breaker has a sharp, spilling front that leaves its foam behind.
6. Surf: the curl can hardly be seen, and old foam on the shallows is too soft up close.
7. Slicks from orbit end at a page edge outside the finest wind page, and their shapes are noise, not eddies.
8. A frame of the reference still needs too many tile reads for its share of 60 frames a second (section 9); the cuts there are not built.

Order: photographs, clouds, breaking fronts, spray, then real coasts from `planet-land`, wakes, tides and the view from under water.

## Downloads to ask for

Access to NASA, ESA and NOAA photograph pages, and the papers listed in section 10 of the review. Without them the picture check is incomplete.
