# Compact objects, fourth pass (23 Dec 2026)

Follows `compact-look-3.md`. Code: `photoreal/tools/objects/compact-look/` and the new shared `stars-look/donor.h`. Pictures: `pass4/` and `rounds4/` on branch `cloud/compact-look-4-images`.

**Labels.** SECONDHAND: seen in a search extract, page not opened · DERIVED: computed or measured by our code · PRIOR: memory. **Nothing is READ and no real photograph could be opened:** this machine's network refuses arXiv, NASA, ESA, Wikipedia and the journals; only web search works. So "looks like the real one" is again a judgement from descriptions and memory.

## Main results

1. **The companion uses the star job's own surface code**, now one shared part. The star job's pair and donor pictures are unchanged in every pixel. Each system bakes it once.
2. **The magnetar's fireball is solved, and is no longer an egg.** It is an arcade of loops that fades outward, white-hot at its feet.
3. **The nova shell is threads, folded sheets and knots** with a steep spread of brightness, a belt and two caps.
4. **Nebula threads near the camera fray like gas**, and the 10 second flight has no pops.
5. **The accretion column fades into a curtain you can now see.**
6. **Stream and discs:** the stream is one torn body lit by the disc; eddies are no wider than the disc is thick.

## 1. What was wrong, and the cure

| Fault | Cause | Cure |
|---|---|---|
| Cream egg with holes | A second surface model, with spots too small and even | `donor.h`: gas relief, spots, mottled heat, stream. The star is 4100 K, not 4500 K: closer to 0.55 solar masses (PRIOR) |
| Two smooth eggs | One opacity for all light, so one sharp skin | Two kinds of light with their own depths (section 2) |
| Orange edge on the crust | Only direct light heated it | Light sent back by the halo softens the edge. It is still there: it is the fireball's horizon |
| Confetti | 2000 knots of nearly one size, drawn first | Threads and sheets first; 5200 knots placed on the threads |
| Wire and wool | A near strand was split into equal copies at a hard limit | Copies differ in width, light and path, and fade in over a factor two in distance |
| Letters near the pulsar | Wisps were cut into short pieces | Long arcs that fade along their length |
| Regular knots on the X-ray ring | Noise with nine bumps a turn | 15 knots with random place, width, strength and life |
| Even skin | One smooth noise | Folds and bare patches |
| Faint second jet | Beaming too strong (0.45 of light speed) | 0.30, and about twice the light in both jets. Both are choices |
| Brush on the column | The top was cut by fine noise | Wall height follows the gas landing there; the top fades over a fifth of its height |
| Brushed cloud | Eddies several disc heights wide | Finer eddies, with nearly equal strength at three sizes |

## 2. The fireball

Known from papers (SECONDHAND) [1-4]: the plasma fills a torus of closed field lines. Light comes in two modes. One scatters as sin² of its angle to the field. The other scatters about (energy / cyclotron energy)² as strongly: 10⁻⁴ at 10 keV in 10¹⁴ G. Most light therefore leaks out near the surface, and the two modes leave from very different depths.

What we solve, at each place along each line:
- **Density:** even inside, then falling by e every 0.085 of the line's size. Each bundle of lines carries its own load. The profile and loads are *chosen*.
- **Heat:** diffusion across the lines from a core of 340 million K (29 keV). The optical depth across the lines has a closed form, so T⁴ = T₀⁴ (τ + 2/3) / (τ_core + 2/3) needs no table.
- **Light:** both modes in three bands, marched along bent rays. The cyclotron energy falls as 1/r³, so opacity in the weak mode grows as r⁶.

Follows without being put in: hot feet and cooler tops, a photosphere that moves with energy, and light that leaves mostly along the field in the sin² mode.

**Left out:** conversion between modes except as a floor of 0.0004, vacuum polarisation, the relativistic outflow that papers need for strong pulses [2], and any motion.

## 3. The nova shell

| Feature | From papers (SECONDHAND) [5-8] | Drawn |
|---|---|---|
| Shape | Prolate for most shells; DQ Her has a slightly pinched central ring; GK Per is barrel-like | Axis ratio 0.80, belt pinched 5% |
| Bands | Equatorial and tropical bands in DQ Her | Belt, two faint rings at 34° |
| Poles | GK Per has extra gas at the poles | Two caps |
| Knots | Hundreds in GK Per; thousands in T Pyx | 5200; numbers fall as 1/light over 500 to 1 (chosen) |
| Tails | Many shapes, pointing away from the star; ablated by a wind | 62% of knots draw a tail, up to 0.16 of the radius, bent |

## 4. The nebula in motion

`flight4.py`: 300 frames from outside, through the cage, to 0.27 of the nebula's radius from the pulsar.

**How pops were tested.** For smooth motion, the second difference between frames falls 16 times when the time step falls 4 times. A pop does not fall. Between steps of 1/50 and 1/200 of a frame the largest jump (99.9th percentile) in the gas falls from 2.1% to 0.17% of full scale (DERIVED), so nothing pops at that scale. Sharing each point between its two depth slices halves what is left (0.34% without).

At full speed a near thread moves many pixels a frame. That strobes, because the film has no motion blur.

**Frame by frame** over all 300 frames: no frame's second difference is more than 3% above the median of its neighbours, so nothing pops or flashes. My first cut passed the same test but looked wrong: a finger that nearly touched the lens broke into fog and round dots (`rounds4/flight-round-2-dots-at-the-lens.png`). The film now fades gas out between 0.26 and 0.07 of the nebula's radius from the lens. The stills use 0.10 to 0.025. A soft red blob still passes the centre near frames 205 to 235.

### Rounds

| Object | Rounds | What each changed |
|---|---|---|
| Binaries | 5 | shared surface · smaller spots, warmer print · torn-rim fault, lit stream, finer eddies · sizes between cells and granules · those kept to close views |
| Nebula | 4 | first fraying, dots · denser fine threads · soft sheaths handled apart · third splitting level, fading near the lens |
| Nova shell | 3 | threads, sheets, knots · belt, calmer patches, no beads · stray tails cut, stronger belt |
| Column | 3 | wall and curtain · smooth braking zone · framing |
| Fireball | 2 | two modes of light · calmer streaks, darker far side |

The brief asked for four rounds each. The nova shell, column and fireball got fewer.

## 5. Cost, and error against cost

"Error" is the mean difference in the finished print, in % of full scale, with the 99th percentile in brackets. Work is counted, so it carries over to a GPU. **No GPU timing was made.**

**Companion** (640 px wide):

| Setting | Error |
|---|---|
| Every pole and octave at each pixel | reference |
| Map 2048×1024 | 0.20% (4.5%) |
| Map 4096×2048 | 0.17% (4.0%) |

One map read a pixel replaces about 400 poles and 20 or more noise calls. Smaller maps are not listed as better: pixels finer than the map fall back to the full function, so their error is near zero but nothing is saved.

**Fireball** (480 px wide):

| Setting | Steps a ray | Error |
|---|---|---|
| Step ×0.6 | 108 | reference |
| Step ×1, noise at each step | 65 | 0.36% (2.9%) |
| Step ×1, loads read from a 6 MB volume | 65 | 0.42% (3.5%) |
| Step ×1, 1 MB volume | 65 | 0.52% (4.8%) |
| Step ×1.7, 6 MB volume | 39 | 0.62% (5.7%) |
| Step ×2.5, 6 MB volume | 36 | 0.79% (8.7%) |
| Step ×1.7, no halo | 29 | 5.0% (16%): the halo is plainly missing |

**Disc from above** (480 px wide):

| Setting | Steps (in gas) | Error |
|---|---|---|
| Step ×0.5 | 169 (143) | reference |
| Default | 112 (95) | 0.13% (1.1%) |
| Step ×1.7 | 88 (76) | 0.24% (2.1%) |
| Step ×2.5 | 78 (67) | 0.38% (3.5%) |
| Step ×2.5, no wind | 70 (21) | 0.41% (3.5%) |
| The same, two sizes of eddy | 70 (21) | 0.56% (4.4%) |

**Nebula from far** (480 px wide):

| Setting | Points | Slices | Glow steps a pixel | Error |
|---|---|---|---|---|
| All | 2.37 M | 32 | 12.3 | reference |
| Merged to 1 pixel | 0.91 M | 32 | 12.3 | 0.08% (0.9%) |
| Merged to 2 pixels | 0.46 M | 32 | 12.3 | 0.26% (2.8%) |
| Merged to 4 pixels | 0.24 M | 32 | 12.3 | 0.61% (6.5%) |
| 2 pixels, coarse glow | 0.46 M | 12 | 2.9 | 0.40% (3.5%) |
| 4 pixels, coarser glow | 0.24 M | 8 | 0.7 | 0.81% (7.3%) |

Ten times farther away, 0.24 M points give no measurable difference.

**Nova shell:** 3.59 M points; merged to 1, 2 and 4 pixels: 2.60, 2.08 and 1.81 M at 0.06, 0.17 and 0.37%. Merging helps less here, because sheet and head points are not neighbours on a strand.

### Can it reach 1 to 2 ms?

| Object | Where the work is | Verdict |
|---|---|---|
| Companion | one map read, one heat read | Yes |
| Nebula, far | about 0.5 M points into 12 slices; glow at quarter size | Plausible. Slice memory traffic is the risk |
| Nebula, inside | near strands split into as many as 20 M points | **No.** Needs splitting on the GPU, only for strands in view, with a cap |
| Fireball | 39 steps; the halo sums 12 lights and 6 noise octaves at each | Not at full size. Bake the halo too and march at a quarter of the width and height: it is smooth |
| Disc | 70 to 112 steps, up to 12 map reads each | **No.** A thin opaque disc should become a height-and-heat map redrawn a few times a second, with the march kept for rim and stream |
| Column | 93 steps | Not worked on |

These curves leave out splitting. The full-size pictures split near strands freely and drew 52 million (far) to 130 million (edge) point stamps, each point counted once per slice and row band it touches. The far view does not need it.

**Baked now:** companion surface, fireball loads, disc flow, thread points and their merged levels. **Still made each frame, though it need not be:** stream gas, halo, glow of the wind.

## 6. Tests

`tests/test_look4.py`, 13 tests: baked star equals the full one, repeated pictures are identical, heated side, spot cover, density without steps, heat leaking outward, feet hotter than tops, volume against noise, merging and sharing keep light, splitting does not pop, belt and caps.

All pass: 13 new, 18 of the third pass, 22 of the second, 18 of the first and 22 of the star job.

Two faults the tests caught in this pass, both fixed:
- The new crust heating warmed every neutron star, not only the flaring one.
- The nova belt held too little of the light.

A third was found by looking: baking the star freed the disc's temperature table while it was in use, which drew black and white rings.

## 7. Kept views

Drawn at 480 px from the third pass's code and from this one: `hole_near`, `hole_skim`, `polar_near` and `caps_mid` are identical in every pixel. `young` and `spinning` differ by one step in one colour value of the whole picture. The star job's `pair` and `donor` are identical too (0.3 scale).

The nebula from far and from its edge were drawn again beside the old ones. Far: the same threads, softer second skin. Edge: same shapes, smoother gas, no wire. My first version of the edge view was **worse** (sheaths broke into dots); it is kept in `rounds4/`.

## 8. What still gives it away

1. **No real photograph** was put beside any of it.
2. **Companion:** the relief is far larger than a dwarf's true granules. It stands for slow, large-scale flows and is a choice taken over from the star job. Very close, spots have soft edges and no threads. No flares or prominences.
3. **Fireball:** nothing moves, and the loops are too neat, like combed hair. Loads are chosen. The edge on the crust is still strong. The outflow that beams the light is missing.
4. **Nova shell:** colours are strong and split cleanly into red and green. Large bright knots saturate into white patches. Caps are weaker than the belt.
5. **Nebula:** in the film, gas nearer the lens than about a tenth of the nebula's radius is faded out, because it still broke into dots there. From close by, the shock ring's knots look like soft pale blocks. The X-ray ring now reads as smooth arcs, with few separate knots. The second jet is visible but faint. Some thick strands inside still look like tangled yarn.
6. **Column:** its top still shows teeth where gas is loaded unevenly. The wall itself is almost evenly bright: the bubbles hardly show.
7. **Disc from above:** short hairs at the finest size, and the outer waves are blurred.
8. **Stream:** a little like cotton; it should stretch more as it speeds up.
9. **Speed:** nothing here has run on a GPU, and the disc, the column and the inside of the nebula are far over budget.

**Next pass:** bake the disc into a height-and-heat map · bake the halo · split strands on the GPU with a cap · motion blur for films · fireball in motion, with outflow · real photographs, once the network allows arXiv, NASA, ESA and STScI.

## Sources (all SECONDHAND)

**1** arXiv 1605.08022, 1507.02924 · **2** 1605.08022 (abstract seen in search) · **3** 2004.09541 · **4** 1511.00475, 1705.01130, astro-ph/0010494, 1208.4212 · **5** 0706.0054, 2202.13946 · **6** 1204.3078, 1210.5884, 1601.00923, 1609.01363 · **7** astro-ph/0310068 · **8** Lloyd, O'Brien and Bode, "Shaping of nova shells by binary motion" · **Pulsar wind** astro-ph/0112250, 1506.07282 · **Columns** 2206.13759 (sideways cooling dominates; bubbles add detail), 2210.06616 (light leaves mostly from the sides) · **Curtains** 1602.01315, 1912.09876 · **Discs** 1111.3068, 2010.00576 · **Stream** Lubow and Shu 1975, 1976, as cited in the search extracts · **Points that do not pop** 2410.08129, 2504.12811

This is fewer than the 15 sources on *drawing* that LOOK.md asks for: search gave abstracts, not production notes.
