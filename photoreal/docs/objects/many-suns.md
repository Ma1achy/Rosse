# Many suns: light at every point, covered suns, and planets with several stars

Code: `photoreal/tools/objects/many-suns/` (shared modules, own views) and `photoreal/tools/objects/one-world/world/` (the joined world, now lit by the list).
Pictures: branch `cloud/many-suns-images`. Contract this follows and changes: `planet-architecture.md`, section 2.5.

Labels: READ (full text), IN PART, ABSTRACT, SECONDHAND, RECALLED (memory), DERIVED, MEASURED (by our own programs), OURS (a choice). Counts are not timings.

## 1. In short

- **Answer to the owner's question.** Yes: the light is asked for at every ground point, every wave, every leaf and every step through air and cloud. Now a *partly* covered sun is right at each of them too: the light falls by the part hidden, turns redder as only the edge is left, and shadows take the shape of what is left of the sun.
- **There is no "the sun" any more.** A world holds a list of sources. One function, `List::at`, answers "what does source *i* give point *p*". One star is a list of length one.
- **The covered disc** is cut into 8 level strips with the light along each in closed form. Worst error of the share: **0.0008** for one cover in 20 mixed random cases, 0.006 in a sweep of 1 260 single covers from 0.05 to 200 star sizes, 0.0007 for two covers, 0.006 for nine leaves (MEASURED). Multiplying the shares of two covers instead was off by up to 0.03 in our random cases, and by 0.2 in the plan's own check.
- **Totality comes out right without tuning.** Our sky light at the middle of a total eclipse is **4.6 lux**; observers read 1 to 5 (SECONDHAND). Against the uncovered day the sky falls 2 700 times and all light 16 500 times; the published 3D simulation has about 2 100 and 23 000 at 0.5 um (ABSTRACT, Emde and Mayer 2007).
- **Systems** of 1, 2, 3 and 6 stars run on closed-form nested orbits, hide each other, light the ground, and heat a small climate that hands its numbers to the weather simulation.
- **WGSL twin** agrees with the reference to 5e-5 on 4 000 random cases, in a software WebGPU.
- **Not done:** no GPU timing; leaves and trees are a stand-in; near infrared ground is extrapolated; thin cloud rings and ice haloes were not redrawn here (section 10). No paper could be read in full (section 3).

## 2. What was there, what changed

| Before (`cloud/one-world-2`) | Now |
|---|---|
| `Scene.s`, one direction, in `march.rs`, `paint.rs`, `ground.rs`, `join.rs` | `Scene.list` and one `Lamp` for each source; every use is a loop |
| Air table averaged over the star's width in 15 slices, so the table belonged to one star | Table made for a **point** of light. All stars share it; width comes in as strips |
| Mountains: a smooth step of the disc's height | The same two shadow tops give the hidden height; strips above that line are summed, darkened edge and all |
| Share of mountains times share of anything else | Solid covers are joined strip by strip; only thin things (cloud, rings) multiply |
| Moon = a second whole frame added on | One more source |
| Later light assumed even sunlight | Spread by how far light really wanders (section 5) |

The nine tests of the joined world that were there before still pass. The drawing of dusk changed for every user of that march (round 7 below): anyone who merges this gets darker, bluer twilight.

## 3. Research

**This session's network refused every paper host** (arXiv, ADS, journals, author pages, engine documentation). Not one paper could be read in full. What was read is public source text on GitHub (as text, never run), author LaTeX, and search digests. That falls short of the brief; section 13 lists what to open.

| Source | Label | What we took, or why not |
|---|---|---|
| Schneegans and others 2022, eclipses without air | ABSTRACT; authors' shader and table maker IN PART | Two ratios are enough for one round cover: a 256 x 256 table. Good fallback for far, airless covers. They multiply up to four covers, which is wrong when covers overlap |
| Schneegans and others 2025, eclipses with air | ABSTRACT; code IN PART | A table for each body with air that includes the bent ring. Ours is one row by angle (`Veil`). By their own comments they take one shadow value per ray, so the lit horizon at totality is missing; ours comes from the march |
| Bruneton and Neyret 2008; 2017 rewrite | RECALLED; code IN PART | Passage times a smooth step for the disc at the horizon. Holds the passage even over the disc |
| Hillaire 2020 | ABSTRACT; companion code IN PART | Sky table 192 x 108, later light 32 x 32. Passage and later light do not know the star, so all suns share them; the view table is mirror-even about one sun, so it is one per sun or one full turn |
| Unreal sky documentation | SECONDHAND | At most two suns; light worked out once a world unless a per-pixel option is on |
| Unity HDRP sky | code IN PART | One march, loop over suns inside each step; discs sorted by distance. Same form as ours |
| Frostbite sky 2016 | RECALLED | Edge darkening of the drawn sun by colour |
| Celestia | code IN PART | Ring shadow by sliding the point to the ring plane, blurred by mip level. Lacks the slant power, which ours has |
| Stellarium | code IN PART | Mixes a totality sky with a normal one by the visible share. Floor of 1/400 is far too bright |
| Soler and Sillion 1998 | ABSTRACT | Soft shadow = blocker folded with the source's shape. With a crescent, crescent shadows follow |
| Fernando 2005; Heitz and others 2018 | SECONDHAND; ABSTRACT | Filter width = gap x sun's width; keep shadow apart from shading, and one for each sun |
| Horizon maps (Max 1988; Fritsch and others 2025) | SECONDHAND | One map, one read a sun. The best form for the live pages |
| Shaw 1978; Emde and Mayer 2007 | ABSTRACT | Totality is lit from outside the shadow; darkest and bluest overhead. Our test values |
| Light readings in totality | SECONDHAND | 1 to 5 lux, five or so readings |
| Yapo and Cutler 2009 | ABSTRACT | Red moon = bent light and long paths; dust sets how dark |
| Garcia Munoz and Palle 2011; Danjon scale | SECONDHAND; RECALLED | Range of umbra colours |
| Baumbach's corona law | SECONDHAND | Mean brightness by distance; structure from `stars-look-3` |
| Mandel and Agol 2002 | SECONDHAND | Closed forms with elliptic integrals: too dear and too fragile in 32 bits for a shader |
| Agol, Luger, Foreman-Mackey 2020 | author LaTeX IN PART | Two-term law, stable overlap area; single cover only |
| Pal 2012; starry 2019 | SECONDHAND; author LaTeX IN PART | Joining arcs of several covers. Strips do the same with no cases |
| Emde's eclipse code in libRadtran | code IN PART | Ring sums for any darkening law |
| Neckel 2005; Neckel and Labs 1994 | SECONDHAND (two transcriptions agree) | The Sun's edge by wavelength, typed into `star.rs`. Past 1.1 um RECALLED |
| Holman and Wiegert 1999 | SECONDHAND (two codes agree) | Limits for a planet round one star or both |
| Mardling and Aarseth 2001 | SECONDHAND | Limit for triples. One digest had the wrong sign on the tilt term |
| Raghavan and others 2010; Tokovinin 2014 | SECONDHAND; ABSTRACT | 56 : 33 : 8 : 3 %, periods about 10^5.03 days |
| Eggleton 1983; von Zeipel, Lucy | RECALLED | Star's grip, darker drawn-out ends |
| Popp and Eggl 2017 | full text IN PART | Climate of a planet round a pair: small swings unless near the inner limit |
| North and others 1981 | RECALLED | Balance climate numbers |

**What existing renderers leave out**, and the reason for this module: a horizon lit in totality; reddening of a thin crescent; joined covers; more than two suns; leaves as covers of the disc.

## 4. The law

**A source** (`suns.rs`): place, radius, light by wavelength at 1 AU, edge darkening by wavelength, and an optional pull (long axis, cross axis) for a star stretched by its companion. **A cover**: place, radius, optional air, and which source it *is*, so that a star does not hide itself. **A ring**: depth against radius, as halving levels.

    light = flux / distance^2  x  cloud x rings x bent light past a planet's air
            x  sum over strips of [ passage(height of strip) x light of the strip's seen stretches ]

**Strips** (`share.rs`). The disc is the unit circle with y up. With I = 1 - a(1-mu) - b(1-mu)^2 the light along a level strip needs three integrals only (of 1, mu and mu^2), each closed. So the shape is worked out once and **any number of bands** use it. Two sums: the whole disc above the floor, less what covers hide. Heights are y = c + e sin t at 8 Gauss points, which makes the round ends smooth. Several covers: the range is cut at each cover's ends, and stretches are sorted and joined before they are taken away.

- *Floor*: the higher of the ground's edge (bent rays included) and the ridge line from the mountain shadow map.
- *Even air*: when the star stands well above the edge the passage is read once.
- *No cover, high star*: no strips at all. This is nearly every point.
- *Large covers* (a planet filling half the sky) keep the true place and curve of their nearest edge.
- *Stretched star*: a shear and scale turn its ellipse into the circle and keep level strips level; covers become ellipses, which are native here because leaves are ellipses.

**How shares are joined.** Moons, planets, stars, ridge and leaves: exactly, strip by strip. Cloud and rings: by product, exact while they are even across the disc; a hard cloud edge across the disc is right in the *picture*, pixel by pixel, but the *light on the ground* takes the cloud's mean there. The reference joins up to 96 covers. The shader joins 24; if it keeps the widest 22 and lets the rest dim evenly, forty leaves come out at 0.25 of the disc where 0.35 is right (MEASURED): **29 % too dark**. So under tall trees the crown's own mean share must take over before the list overflows.

**Planet with air as cover** (`Veil`): each ray grazing the planet is bent and dimmed; its light lands in bins of true angle, so the bright caustic in the shadow's middle stays finite. The star's width is summed on reading. Colour of the red moon and the ring of light round the Earth come from the same rows.

## 5. Sky light under a moon's shadow

Single scattering is asked of the list at each step of the march, so the bright horizon ring comes by itself. Light scattered twice or more has wandered. `shade.rs` follows 1.2 million chance paths per air backward from the ground, once, and stores how far across the shadow the light came from: half within 15 km, nine tenths within 62 km (blue) or 84 km (red), the last hundredth from beyond 140 to 200 km (MEASURED, star at 20 degrees). The share of the sun is then averaged over that spread, against distance from the shadow's middle: 2 tables of 96 rows, made again when the moon moves.

The plan guessed "the mean over about 100 km". That is fair for red and too wide for most of the light; the tail matters most, because it alone lights the middle of totality. **Suggested change to the plan: replace the guess with this table.**

APPROXIMATE: haze taken as scattering evenly after its forward peak; same spread in all directions round the shadow; no light from the corona on the ground (about 0.13 lux of 4.6, DERIVED).

## 6. Systems

`orbit.rs`: a tree of pairs, each with a Kepler orbit solved in 12 fixed steps. `system.rs` turns it, for a turning planet at time t, into the light list. Layouts are tested against the published limits; a leapfrog run confirms the rules on both sides (15 % outside the pair limit lasts 300 turns, well inside it does not). 4 000 seeds give 54.6 : 33.9 : 8.3 : 3.3 % for one to four stars.

| Preset | Light at the planet, by source |
|---|---|
| one | 1 |
| pair | 0.915, 0.085 |
| wide (second star 24 AU off) | 0.9996, 0.0004: some 160 full moons |
| triple | 0.924, 0.076, 0.0001 |
| six (three pairs, after Castor) | 0.945, 0.054, 0.0008, 0.00005, two more far below |

**Ranking** by light in the bands on screen. A source above 2 % keeps full shadow maps; below 0.5 % it has cloud maps of half the sharpness; smooth between. Its light is never dropped.

**Climate** (`climate.rs`). Daily light by latitude summed over all stars, eclipses between them included; ice under a red star reflects less; a banded heat balance; three numbers go to the weather simulation (`planet-clouds climate --teq --tpole --stand`). One star at 1 AU gives 17.8 C, equator 31, poles -7. The six-star world froze over at 0.95 AU and is mild at 0.86. With a second star 24 AU off the equator's dark share of the day falls from 0.50 to 0.25 averaged over the year. That simulation has not been run again for a many-star world.

## 7. Bands

Everything stored is a property; limb darkening, flux and passage are by wavelength. A band switch redoes: the air tables, the star's flux and edge darkening (closed form), and `Wander`. It does not redo orbits, covers, shadow maps, ridge maps or cloud.

Near infrared (0.76 to 1.06 um) is a true record of the air. **The ground there is EXTRAPOLATED** from the red end of the visible pages (`Ground::near_infrared`), green cover told by its rise past 0.69 um. The live renderer must bake it from substances. Saturn's methane bands and thermal glow of the ground are **missing** here.

## 8. Cost

**Work counted in our own march** (feature `count`; the home coast with cloud, one march a pixel, 34 air nodes, 4 steps in cloud; a question is one call of `List::at`, asked twice an air node because the glow round the star has its own table):

| Case | Questions a pixel | Needing strips | Strips | Passage reads | Cloud reads |
|---|---|---|---|---|---|
| 1 sun, high | 91 | 0.8 | 7 | 90 | 25 |
| 2 suns | 186 | 1.9 | 15 | 185 | 39 |
| 3 suns | 253 | 2.6 | 21 | 251 | |
| 6 suns | 451 | 4.9 | 39 | 448 | |
| 1 sun at 2 degrees | 91 | 22 | 175 | 240 | 25 |
| 1 sun, moon over part of it everywhere | 91 | 90 | 729 | 90 | 25 |

So extra suns cost in step with their number and strips are almost free until something covers a sun. A live frame reads air from a view table instead, once for each sun.

A strip with one cover is about 70 additions and multiplications, two square roots and two arctangents (COUNTED by hand from `suns.wgsl`; the sines are constants). Eight strips: about 560. One sum for the whole disc plus one for the cover: 16 strips.

**Per ground pixel at 3024 x 1890, live renderer** (DERIVED; 5.7 M pixels all ground):

| Suns | Table reads a pixel (passage, horizon, cloud depth) | Million reads | Shadow maps, MB |
|---|---|---|---|
| 1 | 3 | 17 | 49 |
| 2 | 6 | 34 | 98 |
| 3 | 9 | 51 | 103 (third coarse) |
| 6 | 18, or 8 with the four faint ones summed in one coarse light volume | 103 / 46 | 116 |

**In partial cover** each point in the half shadow adds, for that sun, 8 strips (560 operations) and no reads while the sun is high. Low sun: 8 passage reads instead of 1. Even a frame wholly in half shadow is 3.2 G operations, small beside a cloud march; not timed.

**Shared by all suns:** passage (point) and glow tables, later-light field, clear-sky table, `Wander`, cloud and ground. **One per detailed sun:** ridge tops, cloud depth, cloud's own near steps. **One per sun and moon:** two rows of 96.

| Setting | What |
|---|---|
| Reference | `fine` = 4: every sum in four parts |
| Default | 8 strips; range cut at the ends of up to 4 covers |
| **Cheap, still right to the eye** | Per page and air block the CPU lists which cover can touch which sun; none for nearly all, so no strips run. In half shadow of one round airless body read a 256 x 256 table by the two ratios; strips only for ridge plus moon, leaves, and wide stars. Suns past the second go through one coarse light volume |

## 9. Tests

`cargo test --release` in `many-suns` (20) and `one-world/world` (14); `node --test tests/wgsl.test.mjs`.

Total equals the sum of single suns, in the list exactly and in a marched frame to 0.4 %; order changes nothing; twins equal one of double light; no jump at any contact; ring, total or dot from distances; night side exactly dark; half-shadow 3 369 km wide against 3 374 by geometry; 1 to 12 lux at mid-totality; pair's dip equals hidden area times brightness there; stretched star; ring gap blurs with distance; presets last; Earth's heat; dusk against the tables; forty leaves joined.

## 10. Pictures and rounds

Small pictures of every round are in `rounds/` on the image branch. Compared with remembered photographs and with published descriptions and numbers only: **no photograph could be opened in this session**, so the owner's rule of three real pictures beside each of ours is not met.

| Round | Worst faults seen | Fix |
|---|---|---|
| 1, drafts | Sky at totality 6 000 lux; corona map mixed with the Sun's own disc, 10 000 times too bright; crown with half a million parts, nearly black; star spots as big hard patches; lava plains of the moon cut out with scissors | Shadow cut at the ground and not at the moon; corona scaled ring by ring to the measured law; fewer leaves; small spots in belts with a paler ring; plains from overlapping basins |
| 2, exposure | Everything burnt out with the sun in view; square edge of the corona map seen as a diamond; second sun hidden by cloud | Exposed as a photographer would; corona goes on past the map by its dust law; clear evening |
| 3, first full size | Bead of light one pixel wide with no flare; telephoto frames brown; moon's shadow on dark sea | Inner blur of a long lens added (`tele`), balance set for a low sun, shadow moved on to cloud |
| 4 | From orbit the camera metered the shadow and burnt out the planet; ring of light round the Earth plain white; circles drawn round the moon's craters | Meter rule changed with height; ring exposed for its colour; crater rims broken up |
| 5 | Comb lines in far cloud behind the ridge at 5 degrees of view; ridge did not cut the disc; hard edge on the orange sun | Clear evening, lower sun, lens blur |
| 6 | Leaf floor in an eclipse showed no crescents | Taller trees, so that gaps are small against the sun's image; all leaves joined |
| 7 | Sky at 10 degrees below the edge pale and even; sun cut 0.05 degrees above the drawn sea | **An older fault of the shared march**: 1 - exp(-d) in 32 bits loses thin sunlit air to rounding and made dusk 2 to 5 times too bright at -7 degrees. Series used for small d: now within 1 % of the air's own tables at -4, -7 and -10 (test). Bent and straight horizon lined up. Totality drawn again |

**What still gives it away**

- The far-star night looks like an overcast day: right in light, but a camera would be seen to struggle. No noise, no night sight.
- Clouds in telephoto show comb lines and grain (the cloud march's steps); from orbit the cumulus fields look like torn paper. Both belong to `planet-clouds`.
- The moon has no relief: near the shadow's edge real craters would show. Its rim is even except for small noise.
- Saturn's globe is too even: no storms, no small waves, no methane tint at the limb.
- Trees: bark is rough noise, all leaves one green and undamaged, no undergrowth; dry leaves on the path are thick wafers with cut sides.
- The corona is one view of one simulated star; prominences hardly show.
- Black sky without stars beside sunlit bodies is honest exposure, but looks empty.
- Near infrared ground is extrapolated (section 7).
- Asked for and **not made here**: near infrared of every scene (only two suns and totality have it), a night in a true triple (the far-star night is set by hand), a full search of the leaf clip for sparkle (four frames were looked at), sun behind thin cloud, halo in ice cloud, a cumulus edge crossing the sun close up, light beams in mist between trunks. The phase tables for the first two exist in `planet-air`; `cloud/sky-light` is working on that sky.

## 11. What must be built for the live renderer

| Piece | Exists | Missing | Memory | Cost |
|---|---|---|---|---|
| Light list on the CPU | `suns.rs`, `system.rs` | TypeScript or WASM binding; `kind: reflects` for moons and giants from their phase table | < 1 KB | once a frame |
| `light.wgsl` | `suns.wgsl`: share, outline, limb | Bindings to the real passage table; `Lit` output; list loop | - | section 8 |
| Point passage table | `air.rs` with `sun = 0` | Upload | 96 x 256 x nodes: 0.4 MB for 4 at 16 bits, twice with glow | 1 read |
| Cover list per page and block | - | CPU cull of sun and cover cones against page bounds | 16 bytes a page | background |
| Ridge tops for each detailed sun | `ground.rs` | One layer a sun, or a horizon map read by all suns | plan's 25 MB a sun | 1 read |
| Cloud depth for each detailed sun | `Deep` | same | 24 MB a sun | 1 read |
| Shadow of a moon on the sky light | `shade.rs` | 96-row texture; `Wander` made by the air worker | 6 KB | 1 read |
| Limb table for bodies with air | `Veil`, `limb_rows` | 512-row texture a body | 8 KB | 1 read |
| Drawn disc, moon's rim, corona | `paint.rs` `beyond` | Body pass; corona map 256 x 256 | 0.5 MB | pixels of the disc |
| Leaves as covers | `wood.rs` `covers` | Walk of plant cells toward each sun; hand-over to the crown's mean share | - | unknown |
| Coarse volume for faint suns | - | all | 1 to 3 MB | 1 read a step |

Order: point table and list; `light_at` in ground and air; cover list; moon's shadow tables; discs and corona; second detailed sun; leaves; coarse volume.

## 12. Changes proposed to the plan

1. Strips run over the **hidden range only**, with sine-spaced heights. Same count, error 0.001 to 0.006 instead of 0.009 to 0.05; small covers need no special case.
2. The 100 km guess for later light becomes the `Wander` table.
3. `LightSource.shape` as long axis plus two factors is enough.
4. A star in front of a star is a cover with the *same id* as a source.
5. Exposure must read the list too: at totality the meter falls by more than ten stops.

## 13. Downloads to ask for

To replace SECONDHAND and RECALLED labels, allow: `arxiv.org`, `elib.dlr.de` and `cgvr.cs.uni-bremen.de` (Schneegans 2025), `acp.copernicus.org` (Emde and Mayer; Koepke), `sebh.github.io` (Hillaire), `opg.optica.org` (Shaw), `iopscience.iop.org`.
