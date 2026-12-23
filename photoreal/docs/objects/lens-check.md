# Is the bending right? (23 Dec 2026)

Tests `cloud/lensing-system` (LS), `cloud/metrics` and parts of `cloud/compact-objects` against a separate reference. Code: `photoreal/tools/objects/lens-check/`. Pictures: branch `cloud/lens-check-images`.

**Labels.** DERIVED = measured here · SECONDHAND = search extract · PRIOR = memory. Paper sites are blocked from this machine, so **no paper was read in full**. The reference formulas are PRIOR; they are trusted because two unrelated routes agree to 2×10⁻¹⁰ rad.
**Units.** Lengths in GM/c². One pixel = 60° / 3024. "Sky" error is the angle between our far direction and the exact one. "Screen" error is how far a feature of the picture is moved; near the shadow edge the sky is squeezed so much that a large sky error can be an invisible screen error. **Limit: 0.1 px on the screen.** Nothing was run on a GPU.

## 1. Answer

**The bending was right in kind and is now right in amount.** Handedness, image order, image swaps, spin sense, shadow shape and the raised disc were all correct from the start. Nine faults were found, all fixed on this branch with tests.

**The odd looks in the earlier sheets come mostly from the background** (section 5). Above all, a galaxy of finite size behind a hole leaves a dark band round the shadow, so the shadow looks 1.2 to 1.4 times too large.

**Still failing:** star images inside the integrated sphere, nearby objects beside a hole seen from outside that sphere, second-order star images, fast or merging pairs, and charge or falling cameras in LS itself.

## 2. Faults found and fixed

| # | Fault | Size before | After | Where |
|---|---|---|---|---|
| 1 | Rays called captured 1.5% outside the horizon. At spin 0.998 that is outside the innermost photon orbit | shadow edge 0.2 px off at r = 10, 1.1 px at 2.1 | 0.002 | `metrics.py`, `path.py`, `speed.py` |
| 2 | sin² taken as 1 − cos² | camera 10⁻⁷ rad from the spin axis: thousands of px. **In 32-bit this starts near 10⁻³ rad** | 0.0002 | `metrics.py` |
| 3 | Second-order bend shared along the ray like the first | 0.024 px on *every* ray leaving the sphere; steps of 0.13–0.18 px at the joins | 0.001; steps ≤ 0.03 | `path.py` `turn_rule` |
| 4 | Direction at the sphere's edge taken from the first-order curve | camera just outside 600: 0.2 px | 0.02 | `path.py` `enter` |
| 5 | Surfaces hit on straight chords between knots; cubic curve between Taylor steps for discs | surface 0.4–9 px, up to 96 px with steps only; disc 1.2 px | 0.001; 0.002 | `scene.py` `curve_knot` |
| 6 | A cluster's bend already done was lost when a nearer galaxy bent the ray | 3.6″ of 19″ | 0.02″ | `path.py` |
| 7 | Two holes at nearly equal distance: the weaker one, taken first, ran the ray past the stronger | up to 33 px, for rays 75–300 from a hole | 0.02 | `path.py` |
| 8 | Turn about the spin axis summed with too few points where it changes fast | 0.5 px at r = 2.1, spin 0.5 | 0.001 | `metrics.py` |
| 9 | One blueshift for all directions near a spinning hole | 6% at r = 6, 40% at 3 | exact | `scene.py` |

Background faults, also fixed: stored-sky seams (up to 0.8 px from the third level on; the likely cause of LS's "unexplained thin line"), far galaxies cut in half at cube edges, second star images lost.

One old LS test expected the join error to fall as (m/b)³. It now falls as (m/b)⁴, so the test was changed to that.

## 3. Pass or fail

Typical / worst, in screen pixels unless noted. "Ours" is LS after the fixes.

| Case | Truth | Error | |
|---|---|---|---|
| Still hole, r = 1000 to 2.1, no spin | elliptic integral (Darwin), Carlson form | 0.0003 / 0.002 | pass |
| Shadow edge, same | Synge | 0.0006 | pass |
| Spin 0.5, 0.9, 0.998; equator, 30°, pole; same distances | analytic Kerr rays | 0.001 / 0.008. Exactly on the axis a few rays differ by up to 0.17, which is rounding in the *reference*: 10⁻⁵ rad off the axis the same rays agree to 0.002 | pass |
| Shadow edge, same | Bardeen, Grenzebach et al. | ≤ 0.008 | pass |
| Einstein rings of order 1, 2 | closed form at finite distance | on the exact lines | pass |
| Order 3 | same | 2×10⁻⁴ rad inside order 2 at r = 30, not resolved | not drawn |
| Uniform sky, far viewer or no spin | constant | exact: brightness follows direction only | pass |
| Constants of motion along a path | energy, L_z, Carter | drift 10⁻⁷ / 4×10⁻⁶ | pass |
| Time symmetry | swapped ends of the ray | exact in the reference (10⁻¹²); ours only through agreement with it | pass |
| Charged hole, with and without spin | Kerr–Newman | `cloud/metrics`: 3×10⁻⁶ sky / 0.002 | pass there; **LS has no charge** |
| Falling in, r = 30 to 0.3 | free fall from rest | `cloud/metrics`: 2×10⁻⁶ sky / 0.07 | pass there; **LS cannot move the camera** |
| Hole crossing at 0.2c | still hole + aberration | reference only | **LS treats every hole as still: wrong by about v/c of the bend** |
| Hard surface at 6 and 4 | exact sweep to the surface | 10⁻⁵ / 0.04 with dense knots | pass |
| same, steps only | | 0.003 / 0.8 at the limb. For a disc, 99% 0.01 but single rays up to 66 | **fail; use dense knots** |
| Disc, first and second crossing, spin 0 to 0.998 | exact crossings | 10⁻⁵ / 0.005 | pass |
| Disc colour shift | Cunningham | 10⁻¹⁵ | pass |
| Star far behind, two images: place, light, mirror | exact lens at finite distance | 0.001; light to 0.1%; handedness right | pass |
| Star at r = 2000 behind | same | 0.03 | pass |
| Star closer than 600 behind | same | **not found at all** | **fail** |
| Third and fourth images | same | **not found**; about 1/6000 of the light | fail, not visible |
| Object in front (camera at 1000, 10⁴) | exact ray to it | 0.0002, 0.03. True shift 0.29 px at 1000: nearly but not exactly unbent | pass |
| Object beside the hole, camera at 1000 | same | **1.7 px**; 0.17 at 10⁴ | **fail outside the sphere** |
| same, placed by the first-order curve | | 0.007 | the cure, not built in |
| NFW cluster | Bartelmann | 0.04% of the bend, 0.008″ | pass |
| Isothermal galaxy | truncated isothermal | images 0.02″, light 2%. 9 terms are 3% off in the core | pass |
| Camera inside a halo | mass field summed along the line | 0.04% | pass |
| Hole in galaxy in cluster, one or two planes | full ray through the summed fields | 0.03″ of 19″ | pass |
| Two holes held still | exact static pair | section 4 | pass |
| Two holes on an orbit | superposed pair | 0.2–0.8 GM/c² | **fail** |

## 4. Two uncharged holes

The medium n = (1+S)³/(1−S), S = Σm/2ρ, is not arbitrary. It is the space and clock rate of two momentarily resting holes (the time-symmetric puncture slice), frozen in time (DERIVED from the formula). Compared with the exact static pair, held apart by a strut (Bach–Weyl; checked numerically to solve the vacuum equations), seen from 100, screen shift in GM/c²:

| Apart | Side by side, median / 90% | One nearly behind the other |
|---:|---|---|
| 6 | 0.04 / 0.13 | 0.003 / 0.007 |
| 10 | 0.012 / 0.07 | 0.003 / 0.014 |
| 20 | 0.014 / 0.08 | 0.007 / 0.015 |
| 40 | 0.012 / 0.05 | 0.005 / 0.013 |

From 100 away, 0.01 GM/c² is 0.3 px. Most of the difference lies between the holes, along the strut, which no real pair has. The strut *defocuses* light (SECONDHAND [1]), so the exact pair is not a better truth there. Coordinates differ too: separations were matched so that the shadows appear equally far apart.

**Against published pictures.** Ours shows the known thin second shadow ("eyebrow") outside each main one. Cunha, Herdeiro and Rodriguez report that the main features follow from the static pair (SECONDHAND [2]). Bohn et al. say a real pair moves too fast to be treated as fixed while light passes (SECONDHAND [3]). Both agree with our numbers. I compared features described in extracts, not the pictures.

**Moving pairs.** Against a superposed orbiting pair the shift is 0.2–0.4 side by side and 0.6–0.8 in line, at every separation from 6 to 100. The cause at wide separation is delay: light passes the far hole earlier. The superposed metric is itself approximate: held still at separation 40 it differs from the medium by 0.09, at 10 by over 1, so below about 20 it is no truth.

| Use the shared medium | |
|---|---|
| Still picture, no spin, 6 or more apart | yes |
| Orbiting pair, slow (wide) | yes, but place each hole where it was when the light passed it. Not built |
| Closer than about 20 and moving, merging, or spinning | no; label as illustration |

**One medium or two separate holes?** Error against the exact pair:

| Apart | Shared medium | Separate, side by side | Separate, in line |
|---:|---|---|---|
| 1000 | 0.009 px | 1.3 | 0.18 |
| 3000 | 0.003 | 0.17 | 0.014 |
| 10,000 | 0.001 | 0.014 | 0.002 |

LS changes over at 3000. **Use 5000** (0.06 px by the inverse-square trend). Spinning holes cannot use the medium, so a spinning pair is wrong by up to these amounts below 5000.

## 5. Joins, 32-bit and compression

| Join | Before | After |
|---|---|---|
| Camera crosses 600 | 0.16–0.22 worst | 0.008 no spin, 0.028 spin 0.998 |
| Ring on screen at closest approach 150, camera 700 to 10⁶ | up to 0.13 no spin, 0.18 spin | 0.007, 0.031 |
| Change of slope there, px per px | 0.0044 | 0.0018 |
| Approach 10⁶ → 12, typical error | 0.024 | 0.001 |
| Orbit at 1000, change per 0.36° | 0.0005 | 0.0005 |

Error maps before and after: sheet `joins-before-after`.

| Path saving (32-bit unless noted) | Typical / worst | |
|---|---|---|
| Taylor 10⁻⁶ | 0.001 / 0.03 | pass |
| Taylor 10⁻⁷ | 0.0002 / 0.003 | pass |
| **RK4, N = 10** (LS's choice for the sky) | 0.10 / 0.11 at r = 100, 0.02 / **0.39** at r = 3 | **fail**: use Taylor 10⁻⁶, 1.8 times the operations, or N = 15 |
| Every 8th pixel + cubic, Taylor, 64-bit only | 0.0003–0.003 / 0.04 at r = 30 and 100; 99% 0.016, worst **0.12** at 1000 | pass, but tighten the filling rule |
| Same with RK4 N = 10, 32-bit | 0.10 / 0.12 | fail: limited by RK4 |

- 32-bit integration gives the same answers as 64-bit. **The set-up of the ray was still done in 64-bit**, in LS's own test and here. Do it on the CPU in doubles, or test it.
- The filling rule compares linear with cubic to half a *footprint*. In 32-bit, where the sky is strongly magnified, rounding alone breaks that and far more cells are traced (5% → 30% at r = 30). Compare in small offsets from the cell's own corner.

## 6. Background, sheet by sheet

| Sheet of `cloud/lensing-system-images` | What looks odd | Comes from |
|---|---|---|
| 01, 04, 08 galaxy behind | wide black zone round the hole | **background.** The galaxy ends; light nearer the edge comes from the empty sky beside and behind the camera. Zone 1.21, 1.31, 1.33, 1.37 times the shadow at r = 13, 41, 61, 151 |
| 01, 08 | thin speckled circle inside the black zone | **plotting.** It is the true shadow edge: the whole sky squeezed into under a pixel, sampled 4 times |
| 08 | "camera at 12" is areal r = 13 | **labels.** Distances there are isotropic; add 1 |
| 02 far | stars inside the ring have no partner | **plotting.** 12-px mesh against a 54-px ring lost 238 of 300 second images (all under 1% as bright). Mesh is now 4 px, none lost |
| 02 near | small cloud not bent | correct: it is in front |
| 03 | star with a hole through it; small island beside it | bending, correct |
| 05, 06, 07 | arcs, ring, counter-image | bending, correct. Sheet 05 is not touched by fault 6 (all masses share one plane) |
| 07 | hole's own bend | correct |
| 09 | thin straight line of error | **background**, very likely the stored-sky seam; not redrawn |
| 09 | lower half dark | background: camera above a disc, looking along it |
| 10 | near side brighter on the left | correct (gas approaching). Spinning-hole colours were off by up to 0.7% at r = 15 |
| all with far galaxies | half galaxies, thin lines without galaxies | **background.** Each cube face had its own galaxies: 98% of the light on an edge stopped there. Now those galaxies are left out, which thins the sky at edges (corners 23% dimmer). The engine must bin across faces |

Also checked: no pole pinch (no latitude–longitude map is used); cells are 0.58 as wide at cube corners; the stored sky points right to 0.0005 px at full size and 0.14 px four levels down. **Not checked:** doubled dust, and noise that loses mean brightness (LS reports the latter itself).

**For judging pictures:** put a full sky all round the camera, not one object in front of it.

## 7. The test sky as a permanent switch

A normal value of the one pipeline, not a debug shader. The bent path must not know which sky it reads.

| Part | Design |
|---|---|
| Parameter | `sky.source`: `universe` or `test`; `sky.test`: grid, checker, quarters, rings, letters, uniform. Saved in scenes and links like any other |
| Uniform | one vec4: kind, step in radians, line half-width, flags. Axis frame: three vec3, from camera to chosen lens, worked out on the CPU |
| Where | at the lookup of the last leg's direction, in place of `scene_background_sky` (`sky-and-lensing.wgsl:98`). The function takes a direction and a footprint, returns radiance; about 40 operations (count, not timing), no texture except letters (512², one channel) |
| Filtering | line edges softened by the footprint from the path's stretch, so the test also shows a wrong footprint |
| Off | far galaxies, stars, cirrus, and exposure adaptation; telescope effects stay optional |
| Points | `stars.test`: 11 numbered points through the ordinary point-image pass |
| Disc and surfaces | `material.test`: numbered tiles by (r, azimuth), through the ordinary disc and surface sampling |
| Stored sky | bake the test sky through the same tiles: seams and levels show at once |
| Overlay | exact lines from a small table (CPU, from this reference) as an optional line layer |

**Kept for the suite** in `lens-check/reference/`: `lens.json` (25 KB: 100 rays with direction, fate and blueshift; 8 shadow edges; ring angles of order 1–3; disc crossings) and four 320 × 200 pictures. Tests to add: (1) path pass against the 80 uncharged rays, under 0.1 px on the screen; (2) uniform sky stays uniform; (3) four pictures, compared away from the shadow edge; (4) step across r = 600 and closest approach 150 under 0.1 px; (5) lenses off gives the unlensed test sky bit for bit.

## 8. What we must build

| Piece | Now | Missing | Inputs | Memory | Cost | At | Needs | Cheap → better |
|---|---|---|---|---|---|---|---|---|
| Test sky switch | none | section 7 | camera, lens | 64 B + 0.25 MB | ~40 ops a pixel when on, 0 off | all | direction at lookup | grid → all |
| Reference tests | `reference/` | engine readback of path directions | json | 25 KB | – | all | path pass | 80 rays → pictures |
| Right joins | `path.py` `turn_rule`, `enter` | WGSL | lens record | – | about +30 ops a bend, one arctangent | far, middle | path pass | – |
| Curve between knots | `scene.py` `curve_knot` | WGSL | knots | – | about 120 ops a sample | near | path | the Taylor polynomial itself |
| Objects near a hole, camera outside the sphere | `path.py` `curve_to` | use it for anything within reach of the hole, out to 2×10⁴ | – | – | ~40 ops an object | middle | – | bigger sphere |
| Star images inside the sphere | none | solver over knot intervals, not only the last leg | knots | – | per nearby star | near | knots | draw as small ball |
| Moving camera | `cloud/metrics`; `truth.aberrate` | aberration before the path | velocity | – | ~20 ops a pixel | all | frames | – |
| Charge | `cloud/metrics` | u⁴ term in the Taylor step; second-order bend 3π(5 − Q²)/4 (PRIOR) | Q | – | one more product | near | – | – |
| Delayed positions of a pair | none | hole placed at the time light passes | orbit | – | CPU | near | light time | snapshot → one delay each |

Order: test sky and reference tests; joins; curve; moving camera; nearby objects and stars; delays; charge.

## 9. Weakest points

- The reference formulas are from memory. Two independent routes agree for spinning and charged holes, but both could share a wrong *convention*; the prograde side being flat, on the left with spin up, is the check on that.
- No truth for a real, moving, close pair. That needs numerical relativity data.
- Tests: 53 pass (22 here, 31 in `lensing-system`).
- Everything is CPU double precision, apart from the 32-bit integrator test.
- The spinning-hole sheets were drawn just before fix 8. It does not change r = 10 visibly.
- The magnified, filtered look (footprints, shimmer in motion) was not tested.

## 10. Sources

All SECONDHAND unless marked. **1** de León, Frauendiener & Klein 2025, [2512.12032](https://arxiv.org/abs/2512.12032v1) · **2** Cunha, Herdeiro & Rodriguez 2018, [1805.03798](https://www.arxiv.org/pdf/1805.03798); static pair [1802.02675](https://arxiv.org/pdf/1802.02675) · **3** Bohn et al. 2015, [1410.7775](https://arxiv.org/pdf/1410.7775) · Kerr rays: Gralla & Lupsasca 2020, [1910.12881](https://arxiv.org/abs/1910.12881) · Shadow at finite distance: Grenzebach, Perlick & Lämmerzahl, [1403.5234](https://arxiv.org/pdf/1403.5234); moving viewer [1502.02861](https://arxiv.org/pdf/1502.02861). PRIOR: Darwin 1959; Synge 1966; Bardeen 1973; Cunningham 1975; Luminet 1979; Dexter & Agol 2009; Beckwith & Done 2004; Bartelmann 1996; Carlson (DLMF 19); Bach & Weyl 1922.

**Downloads to ask for:** access to arxiv.org from cloud sessions; one frame of the Bohn et al. pictures with its camera data.
