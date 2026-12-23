# Magnetic fields and the light they make

23 Dec 2026. Code: `photoreal/tools/objects/planet-aurora/`. Pictures: branch `cloud/planet-aurora-images`. Sources: `aurora-rendering-review.md`, numbers in [ ].

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED (our arithmetic or test), PRIOR (memory), OURS (a choice). The session's network refused every paper, so most outside numbers are ABSTRACT or PRIOR.

## 1. In short

1. **Aurora is a flat map times a height table.** The map holds where electrons land, how strong, how energetic. The table holds what light each energy makes at each height. Both are small.
2. **The map comes from a flow, not from noise.** An arc is a charged sheet with plasma streaming opposite ways on its two sides. That shear rolls it into curls and spirals. We use an exact flow (Stuart's row of vortices), trace each map point back through it, and read a straight arc there. No simulation history: any time can be asked for.
3. **March the thin light through the map and skip empty sky.** 268 map reads a pixel instead of 2871, with 1-2 % error (section 6).
4. **Where it happens follows from the body's field:** trace lines out, find where they reach the wind. One rule gives Earth's oval, Uranus's lopsided pair and Mars's patches.

## 2. The field

`field.py`. **One shared read:** `b_at(x, y, z, g, h, crust, outer)` gives the vector anywhere, `trace` and `line` follow it. Solid harmonics by recursion, no poles, no trigonometry. EXACT for its coefficients (tests: dipole, no divergence, no curl, two harmonics written out by hand).

**Strength from the record** (`seeded_gauss`)

| Body | Rule | Ours / measured dipole, nT |
|---|---|---|
| Earth | B from core heat flow, 0.03 W/m2 [23] | 33,300 / 29,800 |
| Mercury | same, under a stable layer 0.45 of the radius (OURS) | 341 / 190 |
| Venus, Mars today | no convecting core: zero; Mars keeps magnetised rock | 0 / 0 |
| Jupiter | mass, light, radius [24] | 489,000 / 417,000 |
| Saturn | same, stable layer 0.1 (OURS) | 59,900 / 21,200 |
| Neptune | same, times 0.3 for a thin, poorly conducting shell (OURS, set by Uranus and Neptune) | 16,900 / 14,200 |

The law itself scatters by about 60 % [24], so a factor of 3 is the claim, no more. The dipole share (0.55 of the field) and three of the constants above are set by known planets, so these rows are a fit, not a prediction. Tilt, longitude and higher poles come from the seed: small tilt when a dipole leads, any tilt otherwise.

**Presets** use measured coefficients. Tilts come out at 9.2, 10.3, 0, 58.6, 46.9 and 4.3 degrees for Earth, Jupiter, Saturn, Uranus, Neptune and Ganymede; off-centre distance 0.35 R for Uranus, 0.49 R for Neptune, 0.20 R for Mercury. Only Earth's coefficients were READ; the rest are PRIOR and need one check against a table. Mars is seeded buried dipoles, strong in one hemisphere: like Mars, not Mars.

## 3. The wind and the storm

`wind.py`, a function of star, distance, time and seed. Speed, density and field with slow and fast gusts; eruptions hashed by day of birth. Then:
- **Magnetopause** from pressure balance; 10.2 Earth radii at 2 nPa. Pressure alone gives 44 R at Jupiter where 60-90 is seen (PRIOR): the moons' gas adds pressure, the `inner` input, not yet set.
- **Bow shock** 1.3 times that; tail radius 2.2 times (PRIOR).
- **Coupling** [31], then a storm index 0-9.
- **Oval**: poleward edge where the last closed line lands; outer edge within 4 degrees of 65.2 - 1.04 Kp [32] (test at 2 and 8). For a world 2000 times harder pressed: magnetopause 3.1 R, oval at 45 degrees from the magnetic pole.
- **Storm clock**: growth 60 min, brightening 3, spreading 30, patches after 25-60, fading by 2-3 h.
- **Moons**: a moon's line is traced down to the planet. Io's trail is the feet of the places it has just passed. `io_power` gives about 1e12 W (PRIOR for the check).
- **Air**: `air_loss` gives kg/s for a bare or shielded body, for the record. Set to Mars and Earth, which lose about the same today (PRIOR).

**Weakest link.** Jupiter's main oval is set by gas that lags the planet's spin at 20-40 R, on lines stretched outward. We place it with one number, a dipole-equivalent colatitude of 15.8 degrees (OURS).

## 4. The light

`light.py`. Electrons in, seven receiver channels out: X, Y, Z, rods, and a camera's R, G, B.

- **Ionisation**: Fang et al. 2010 [11]. Their scale height is kT/mg; using the density gradient instead broke energy conservation by 39 %. With the right one it closes within 8 % from 0.2 to 60 keV, and we then normalise exactly.
- **Air**: 1976 standard column, then each gas alone in a rising temperature curve.
- **Chemistry**: sources and losses of O(1S), O(1D), N2+, N2(B), with quenching. APPROXIMATE; yields are scaled to 230 R of 427.8 nm and about 1 kR of green per mW/m2 (PRIOR).

| Energy, keV | Green peak, km | Green | Red | 427.8 nm |
|---|---|---|---|---|
| 1 | 155 | 449 | 528 | 142 |
| 4 | 118 | 855 | 178 | 178 |
| 8 | 109 | 1021 | 86 | 194 |
| 25 | 100 | 833 | 19 | 203 |

(Rayleighs per mW/m2, DERIVED. The red line peaks at 264 to 232 km.)

- **What falls out unpainted**: green low, red high, violet and pink at the foot of hard arcs, tall soft rays, bright arcs lower than faint ones.
- **Red is blurred by time**: it shines for about half a minute at 250 km, so its map is the sum of the footprint at six past moments.
- **A camera is not an eye.** The eye barely sees 650 nm, a sensor does. Through the eye's curves the pink lower edge vanished and green turned olive; per-line sensor response fixed both. The dark-adapted eye picture is grey with a hint of green in the brightest folds, as people report.
- **Other air**: hydrogen glows in H-alpha, H-beta and a blue continuum, brightest in ultraviolet, where hard electrons look redder because methane eats the short waves. Carbon dioxide air: green 557.7 nm near 130 km. Strengths PRIOR. Saturn's pink-to-purple change with height is not modelled.
- **Airglow**: thin layers at 87-97 and 265 km with gravity waves, on the Earth-like worlds. Not yet on giants.

## 5. The shapes

`foot.py`. Each arc is 14 numbers. Two rows of vortices ride on it: folds and curls at a fifth of the size.
- **Thickness is kept.** Traced distance is divided by its own gradient, so a wound sheet stays a sheet.
- **Rays** are strengths along the arc in traced coordinates, at 9, 2.4 and 0.7 km, living 14, 5 and 1.8 s, so they ride with the plasma.
- **Width** 5-9 km half-width when quiet, down to about 1 km in the break-up. A quiet arc drawn 3 km wide was nearly invisible from the side; the measured 18 km [15] fixed it.
- **Diffuse light, black aurora, pulsating patches**  are laid over the arcs. Patches keep their shape, drift, and blink about every 8 s. They use 25 keV electrons, which stop near 100 km; the 85-95 km seen [20] needs harder ones still.
- **Storm**: the lowest arc brightens, folds, and spreads poleward; patches and fading follow.
- Whole planets use the same code on a strip laid round the magnetic pole, folded only near midnight.

## 6. Ways to draw it, compared

640 x 360, sky full of break-up, field of view 100 degrees. `compare.py`; picture `methods.png`. Counts are measured; machine times here say nothing about a GPU.

| Way | Map reads a pixel, mean (worst) | rms error / mean light: 3-12, 12-30, 30-90 degrees up | Verdict |
|---|---|---|---|
| Dense march | 2871 (4123) | reference | reference setting |
| **March, skipping by distance to the nearest lit block** | **268 (597)** | 0.022, 0.013, 0.010 | default; difference invisible even at 30 times contrast |
| Same, 2.6 times longer steps | 121 (250) | 0.180, 0.091, 0.089 | cheap; shows ripple on thin sheets, needs a softened map first |
| Radial table | 1, plus a table of 2048 x 1325 | 0.73, 0.142, 0.131 | whole sky at once; poor near the horizon |
| Solving rays against sheets [8] | one per sheet | not built | cannot fold over itself, so no curls |

**Radial table, ours.** Straight field lines all meet at the magnetic zenith. Every direction with one heading around it reads the same straight line of the map, only stretched. In log distance that is one 1D convolution per heading. Electron energy moves the height profile, which needs 8 separate products for 2.5 % (3 products leave 34 %). So it costs about as much as the march, and the planet's curve breaks it below 12 degrees. Useful for light on the ground and for reflections, where softness does not matter. Not a replacement.

**Cost at 3024 x 1890** (5.7 M pixels, operation counts, no timings)

| Part | Count | Memory |
|---|---|---|
| Thin march, worst view | 5.7 M x 268 = 1.5 G map reads, each with one height-table read | map 2 levels: 1500^2 + 1800 x 1300 texels x 3 half floats = 27 MB; 1024^2 + 512^2 would do at 8 MB |
| Smooth march (diffuse, red, airglow) | 60-120 steps | 825 x 750 x 2 = 2.5 MB |
| Map refresh | up to 26 steps x 2 flow reads, about 60 operations each = 3 k operations per lit texel and arc | 1D row tables, 53 x 700 x 5 |
| Height tables | none per frame | 25 x 256 x 3, 150 kB |
| Globe | 14-90 steps, only pixels that cross the shell | equirect map, or a 9000 x 600 strip |

1.5 G reads a frame is too much for 8 ms on a laptop. The three cuts to try next, in order: (1) soften the map to the step length before the long-step march, so 121 reads become usable; (2) reuse last frame's sky, since only rays change within a second; (3) refresh an eighth of the map per frame.

## 7. What we must build

Paths under `photoreal/src/`. Line numbers for this branch.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Field coefficients | none | 24 numbers in the body record; crust list | core, heat, spin, seed | 100 B; crust 6 kB | once | all | `planet-kinds` record (not pushed yet) | dipole and centre / to degree 4 |
| Field read in WGSL | none | port of `b_at` | coefficients | - | about 45 operations per harmonic; dipole 20 | when tracing | - | dipole for tilt, full trace on the CPU |
| Wind and storm clock | none | port of `wind.py` | star record, clock | 64 B | once a frame | all | star record | as is |
| Oval placement | none | CPU worker traces 180 x 360 lines | field, wind | 64 k floats | up to 900 steps a line, once a planet | over 1 px | worker | circle round the offset pole / traced map |
| Footprint map | none | compute pass, 2 levels round the camera | arcs, clock, seed | 8 MB | 3 k operations a lit texel and arc | under 3000 km | storm clock | globe strip only / two levels |
| GLOW primitive | prim kinds 1-4 (`photometric/volume/layout.ts:62`); prims reach the march by node (`shaders/photometric/volume/vt-sample.wgsl:369`) | kind 5: shell with map, table and skip distances; own step placement | map, table | 1 prim, 96 B | section 6 | over 1 px | march order with `planet-air` | shell glow / curtains |
| Seven receivers | 3 bands per layer (`shaders/photometric/stellar-field.wgsl:77`) | per-line sensor response baked into the table; rods for the eye view | instrument | in the table | none | all | instrument curves | camera RGB / plus rods |
| Light on ground, sea, cloud | none | sky irradiance, 8 x 24 directions | low-resolution sky | 3 kB | 40 directions a refresh | under 20 km | `planet-land`, `planet-ocean` | one value / radial table as mirror |
| Far point | none | total light by line | oval | 32 B | none | under 1 px | point pass | sum of the map |

**Build order.** 1 record fields, wind, clock. 2 height tables with receivers. 3 oval strip and shell on the globe. 4 footprint map and skipping march. 5 light on the ground. 6 giants, moons, airglow on every world.

**Light is kept from near to far** because brightness is linear in the map: averaging the map and then marching gives the average picture, except for the energy lookup, which is slightly curved. A test covers the map part only; the hand-over from map to strip to point is not built or tested.

## 8. Rounds, and what gave each away

No photograph could be opened, so these are judged against the written target list.

| Round | Three worst faults | Cause fixed |
|---|---|---|
| 1 | dark; no mountains; brown cast | exposure; land height; red airglow too strong |
| 2 | black band at the horizon; olive green; quiet sky all diffuse | light map cut at 900 km; eye curves used as a camera; diffuse flux |
| 3-4 | flat; pale; horizon still dark | film curve; light scattered by the air put back |
| 5-6 | too pure green; quiet arc missing; stars dominate | sensor curves per line; arc width from measurement |
| 7-8 | globe rings like beads; blown day side; olive glow | folds only near midnight; camera in shadow; energy floor |
| 9-10 | Jupiter seen from the wrong side; Io's tail in dots; blotchy polar cap | pole longitude; denser trail; thin warped filaments |
| 11-12 | toy trees; blobs of snow; no water | branch shapes; finer ground; shore position |
| 13-14 | corona only a ribbon; eye view black; plane's horizon | crowded rayed sheets; eye gain; near air |
| 15-16 | even comb in the rays; Uranus's ovals at the edge; patches smeared like rays | uneven ray spacing; one view per hemisphere; hard electrons for patches |

**Target list, final views.** Shown: 1 sharp foot, 2 bright folds, 3 uneven rays, 4 many heights, 5 corona, 6 colours by height (pink foot in the plane view, faint elsewhere), 7 curls and spirals, 8 diffuse glow, 9 contrast, 11 quiet against storm, 12 orbit, 14 eye against camera. Partly: 10 (snow yes, streaks on water weak), 13 (folds and rays in the clip; patches as three moments in `allsky.png`).

**What still gives it away.** Folds in one arc are too alike in size. Where a sheet is seen edge-on, fine stripes one map texel apart remain (0.2 km is 1.4 pixels there): the near map needs a 0.1 km level. Snow is smooth at our feet. The globe's arcs are too thin and even, with little of the ragged bulge of a real storm. Clouds below the spacecraft are soft noise. Jupiter's polar light is decoration placed by hand.

**Next pass.** Read the papers and set real frames beside ours. Let arcs branch and merge. Give the storm bulge its own shape. Use the real weather, land and sea maps.

## 9. Report

**Found.** Aurora splits cleanly into a flat map and a height table, as Lawlor and Genetti showed. Two things others leave out make most of the difference: the map must come from the sheared flow of the arc itself, and light must be recorded through a camera's response, not the eye's.
**Built.** Field, wind, storm, light, footprint, march, globe, scenes, tests (22), pictures and a clip. CPU reference only; no GPU version.
**Must build.** Section 7: the body record, the worker's line tracing, a footprint pass, and one new primitive kind.
**Weakest points.** No paper could be read and no photograph set beside ours. The worst-case march is still about 1.5 G map reads a frame at full size, too many for the 8 ms budget. Jupiter's oval is placed by one chosen number. Hydrogen and Mars brightnesses are from memory. The shared record (`planet-kinds`) and glow tool were not pushed when this ended, so ours are stand-ins. The shared wind field (`planet-ocean`) came late and is not joined: airglow waves and lake ripples still use their own noise.
