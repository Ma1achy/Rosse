# The moving observer: what any fast or deep-set camera sees (23 Dec 2026)

Scope: the camera's own motion and depth, and what a change of frequency does to all light in the engine. Metrics belong to `cloud/metrics`, lens systems to `cloud/lensing-system`, holes to `black-holes.md`.

Tags: **EXCERPT** = a search tool's summary of the source; nobody here opened the page. **DERIVED** = worked out here. **TESTED** = checked by our code in `photoreal/tools/objects/moving-observer/`. **PRIOR** = memory.

> **Read this first.** This machine could reach only package registries, so **no paper was read in full**. The brief asks for 15 rendering sources read in full; that is not met. All outside facts are EXCERPT or PRIOR. The physics does not rest on them: it is derived and tested here.

## Main findings

1. **One number per pixel does everything:** g = ν_camera/ν_source. Together with "where does this pixel look", it covers motion, gravity, dragging of space, moving sources, expansion and warp bubbles. The same drawing call made every sky picture.
2. **Live marching needs no extra bands.** g is known for a ray *before* it is marched, so march the same three channels at slid rest wavelengths. The price is one more axis on the band tables: about 98 rows, 0.5 MB, 2% typical error for any speed to 0.9999c (TESTED).
3. **Only stored light needs many bands:** the far-sky map, light bricks and anything cached. 4 bands per octave with log blending gives 3% typical error at 0.1c, 6% at 0.5c, 12% at 0.9c; 8 per octave gives 1, 2 and 3% (TESTED). This replaces the "8 bands from 0.2 to 1.3 µm" guess in `black-holes.md` 3.3.
4. **The infrared is not optional.** At 0.99c the eye ahead sees rest light of 5.6–10 µm; at 0.9999c, 56–100 µm. The sky ahead is then the *glowing dust* of the Galaxy, not its stars. A table that stops in the near infrared would draw it black.
5. **The microwave background is not visible at 0.9999c** (it is 385 K dead ahead). It passes 1000 K at γ = 183, 3000 K at γ = 550. At γ = 1500 it is an 8,200 K ball a tenth of a degree across.
6. **There is no smooth "starbow", but there are coloured rings.** Stars only change temperature. Emission *lines* have one colour at each angle from the flight line, so glowing gas draws true rainbow arcs.
7. **Single precision fails with the textbook formula:** 0.05% error in g at 0.9999c and 27% at γ = 2236. A rearranged form holds 3×10⁻⁷ at any speed (TESTED).
8. **A warp bubble has a simple exact law from the bridge:** g = 1 + (v/c) cos θ_sky. Above light speed a black cap opens behind the ship, from sky angle arccos(−c/v).

## 1. The rule

With k the photon's four-momentum and u each four-velocity (DERIVED, standard; TESTED):

**g = (k·u_camera)/(k·u_source)**

| Light | Seen as |
|---|---|
| Surface brightness | I_ν(ν) = g³ I_source(ν/g), because I_ν/ν³ is the same for every observer |
| A line | total g⁴, at wavelength λ/g |
| A blackbody at T | a blackbody at gT, exactly |
| A point | g³ μ F_source(ν/g), μ = solid angle seen / solid angle on the source's sky |

- In flat space μ = 1/g² comes out of the direction map itself. A separate rule for stars would count it twice.
- **Never multiply RGB by a power of g.** Three numbers do not say what lies beyond red.
- Factors multiply in any order: motion × gravity × expansion 1/(1+z).

**Flat space.** With n the direction to the source in the star frame and d in the ship: g = γ(1 + β·n) = 1/(γ(1 − β·d)). For 32 bits write 1 − βμ as (1−β) + β(1−μ), take 1−β from the CPU, and 1−μ = |d_perp|²/(1+μ) ahead.

**The picture depends only on the event.** A moving camera and a still one at the same place and moment receive the same light. The moving view is the still view, slid and re-aimed. So a fast fly-past is a normal march from that point with a changed ray direction. No moving geometry is needed.

### Each case plainly (all TESTED)

| Camera | What it sees | Exact value |
|---|---|---|
| Held still over a hole, no spin | whole sky blue-shifted by ONE factor | 1/√(1−2/r): 1.22 at r = 6, 1.73 at r = 3 |
| Held still over the stars beside a **spinning** hole | still one factor for the whole sky | 1/√(1−2/r) on the equator |
| Carried round with space ("zero angular momentum") | the two sides differ | g = (1 − ωλ)/N; at r = 5, spin 0.95: 1.17 to 1.42 |
| Circular orbit | aberration, beaming, both sides | g = u^t(1 − Ωλ); same place: 0.72 to 2.30 |
| Falling from far away | the sky behind reddens, a rim brightens | behind: 1/(1+√(2/r)), which is 1/2 at the horizon; same place: 0.61 to 2.72 |
| Far and still, light only *passes* the hole | **no change of frequency at all** | g = 1, any spin, any path |

The last two rows answer the usual confusion. Dragging changes the light's *direction and timing* for everyone, but its *frequency* only for a camera (or source) that is itself carried round or moving. λ is the light's axial angular momentum over energy, N the lapse, ω the dragging rate.

### Speed table (DERIVED)

| Speed | γ | g ahead | g behind | Front half of the sky fits within | Rest light the eye sees ahead (0.55 µm) | Microwave background ahead |
|---|---|---|---|---|---|---|
| 0.1c | 1.005 | 1.11 | 0.90 | 84° of the axis | 0.61 µm | 3.0 K |
| 0.5c | 1.155 | 1.73 | 0.58 | 60° | 0.95 µm | 4.7 K |
| 0.9c | 2.29 | 4.36 | 0.23 | 26° | 2.4 µm | 11.9 K |
| 0.99c | 7.09 | 14.1 | 0.071 | 8.1° | 7.8 µm | 38 K |
| 0.9999c | 70.7 | 141 | 0.0071 | 0.81° | 78 µm | 385 K |

### Delay and apparent turning
- A thing seen now is seen where it was at t_e = t − |x − x_s(t_e)|/c. Uniform motion has a closed form; any path slower than light converges by repetition (TESTED).
- **Objects at rest in the star frame need no delay step.** Delay matters for what changes there: orbits, spins, pulses, other ships.
- **Apparent turning.** Something that *appears* square to the flight has already been passed: its true direction is cos θ = −v/c. We see its rear side. Length contraction is never seen as squashing; a ball keeps a round outline (TESTED at 0.9c).

## 2. Faster than light: two honest options

Nothing can move faster than light through flat space, so no "view at 2c" exists there. The rule gives no real answer and must not be stretched to one.

**A. Warp bubble** (Alcubierre 1994; HYPOTHETICAL). Space in front shrinks and behind grows; the ship floats at rest inside. Our tracer integrates it exactly for any speed history. From the bridge, constant v in units of c:
- g = 1 + v cos θ_sky. Head-on light gains 1+v, as Clark, Hiscock and Larson found (EXCERPT [9]). Light from exactly 90° is neither moved nor shifted (EXCERPT [9]; TESTED).
- For v ≥ 1 nothing from sky angles beyond arccos(−1/v) arrives: a **black cap**, rimmed in deep red. The cap is a horizon. Nor can the ship send signals to its own front wall, so it cannot steer the bubble from inside.
- From outside at v > 1 the bubble comes without warning. Then two images part: one runs on ahead, the other runs *backwards* along the path into darkness.
- Known problems: it needs negative energy density; swept-up particles would arrive hugely blue-shifted (EXCERPT [11]); quantum effects may wreck it above c (EXCERPT [12]).

**B. "Ignore relativity".** All four switches at zero. The camera is simply placed along the path. Label it as a travel aid, not physics.

**Changing mode without a jump.**
- *Rocket to bubble:* brake to rest, then raise v from zero. At the join both are plain flat space at rest, so pictures and first changes agree (TESTED to 3×10⁻⁵). In `clip-hand-over` the picture changes least at the join: 0.2 grey levels a frame against 11 while braking. Both can overlap: apply the boost first, then the bubble map.
- *Rocket to B:* every switch is a number from 0 to 1. Slide all four down over about a second at fixed speed, then let the speed pass c. The light never sees a β of 1 or more: hold it at the last real value while the switches are above zero.
- *B to bubble:* B at zero switches is the still view, which is also the bubble at v = 0.
- Exposure must follow with a lag. The scene's brightness changes by up to 10⁸.

## 3. The switches

They are exponents in the one rule, not separate code. With g the true ratio:

| Switch | On | Off |
|---|---|---|
| Aberration | look up the boosted direction | look along d; μ = 1 |
| Colour | spectrum slides by g_c = g | g_c = 1 |
| Beaming | total light × g⁴ | × 1; each pixel keeps its total light |
| Delay | sources at emission time | sources now, in star time |

I_seen(ν) = g⁴ᵇ · I_source(ν/g_c)/g_c. With all on this is g³ I(ν/g). Default: all on.

## 4. How others draw it, and what we take

EXCERPT unless marked. Few costs were visible, and none is guessed here.

| # | Source | Method | Good | Wrong or missing | We take |
|---|---|---|---|---|---|
| 1 | Weiskopf, Kraus, Ruder 1999, ACM TOG 18(3) | photon counting; per wavelength L′ = D⁻⁵L in their sign | fixed an earlier wrong radiance rule | – | the invariant, tested again |
| 2 | Weiskopf, survey (Dagstuhl 2010) | polygon, ray-traced, image-based and texture methods | says which effect lives where | – | treat motion as a texture look-up |
| 3 | Weiskopf, Kobras, Ruder 2000, "Real-world relativity" | re-map filmed panoramas | real scenes at speed | a camera records no infrared | stored sky as panorama, in many bands |
| 4 | Müller, Grottel, Weiskopf 2010, TVCG 16(6) | screen footprints, then local ray tracing on the GPU | many movers, sharp edges | polygons only | one image-space step for direction and colour |
| 5 | Savage, Searle, McCalman 2007, Real Time Relativity | cube map; each pixel's photon transformed in the shader; × D³ | real time early on | three colours only, which they call a significant limit; saturates | the map; not the colours |
| 6 | Sherin et al. 2016, OpenRelativity | vertex and pixel shaders in Unity | playable | UV and IR invented from textures (PRIOR) | nothing new |
| 7 | Jarabo et al. 2015, CGF 34(8) | time-resolved light, turning sensors | delay and time dilation together | needs time-resolved data | delay as its own switch |
| 8 | Riazuelo 2019, "Seeing relativity" I–III | ray tracing; stars as points through the inverse map | clean stars at no extra cost | – | same idea: our star mesh |
| 9 | Clark, Hiscock, Larson 1999 | rays traced out from the bridge, reversed | first true bridge view | constant speed | test values |
| 10 | Müller, Weiskopf 2012; Tübingen and Stuttgart warp pages | geodesics, inside and outside | outside views | – | what to show |
| 11 | McMonigal, Lewis, O'Byrne 2012 | particle paths | cost of arriving | – | the warning above |
| 12 | Finazzi, Liberati, Barceló 2009 | quantum fields | – | – | the warning above |
| 13 | James, von Tunzelmann, Franklin, Thorne 2015 | ray bundles, filtered in space and time | no flicker | the film left out the shifts (PRIOR) | footprint from neighbouring rays |
| 14 | Bruneton 2020 | bend table; stars in a cube map; 3D colour table by colour and Doppler factor | blackbody slides as T, real time on a GTX 960 | colour table is blackbody-like | table over log g |
| 15 | Schnittman, NASA 2024 | ray tracing; about 5 days on 0.3% of a 129,000-core machine | the fall itself | offline | the fall as a clip |
| 16 | EuroVis 2023, spectral volume rendering | piecewise linear spectra, interactive, keeps Doppler | closest to our band store | – | bands with blending; ours in logs |
| 17 | Bizzozero 2026, arXiv 2609.16180 | delay solved as roots over recorded paths | image pairs beyond signal speed | not relativistic, needs history | delay as a root; ours from closed paths |
| 18 | McKinley, Doherty 1979 | computed star fields | showed there is no starbow | stars only | finding 6 |
| 19 | Spencer et al. 1995 | glare of the eye as a spread function | brightness reads as brightness | – | our glare |
| 20 | Hornof et al. 2025 | the turning effect photographed with laser pulses | real proof | – | the planet strip |
| 21 | SpaceEngine warp shader (forum post) | faked shifts | looks lively | not traced | nothing |

**Usual mistakes:** RGB scaled by D³; stars smeared with the map; magnification applied to surface brightness; infrared missing; bodies drawn squashed; a rainbow painted across the stars.

## 5. What must change in the engine

One observer for the frame today: three bands at one redshift, fixed before anything is marched.

| Where | Today | Change |
|---|---|---|
| `src/photometric/spectra.ts:507` `compileBandLut` | 331 rows for one `redshiftZ` | same rows × 98 steps of log g. The redshift control is the same slide |
| `src/photometric/spectra.ts:299`, `:315` | band weights and lines at one z | call per row; lines come out exact, because the filter curve is read at λ/g |
| `src/photometric/spectra.ts:490` `transportKey` | a new z rebuilds tables and re-deposits dust | speed must NOT be in this key |
| `src/shaders/photometric/tile-cull-count.wgsl:70` | star light from the one table | add the g row per star |
| `src/shaders/photometric/tile-cull-count.wgsl:315` | drops everything behind the camera plane | boost first, then test: at 0.9c stars up to 154° from the flight line appear in the front half |
| `src/shaders/photometric/dust-volume-march.wgsl:826` and `:162`, `:507` | ray direction from the camera matrix | one boost after it; same eye |
| `src/shaders/photometric/stellar-field.wgsl:75`, `:200` | `Light` = 3 observed bands; one spectrum per population | read the ray's g row once per ray |
| `src/photometric/renderer.ts:1587`, `src/photometric/volume/layout.ts:79` | one dust extinction per band per frame | extinction by the ray's g row |
| `src/shaders/photometric/volume/vt-fill.wgsl:394`, `:428`, `src/photometric/volume/layout.ts:114` | light groups hold band flux in *observed* bands | hold 4 rest-band groups; slide when read |
| `src/shaders/photometric/volume/dust-ir.wgsl:7`, `src/photometric/volume/dust-ir.ts` | dust glow from the same table | same new axis; it already reaches 1000 µm |
| `src/shaders/photometric/sky-and-lensing/sky-layers.wgsl:255` | nearby galaxies: fixed RGB each | two or three component spectra each |
| `src/photometric/physics/nebular/fields.ts:127` `nebBandTable`, `src/shaders/photometric/volume/vt-traverse.wgsl:84` | glowing gas as light per frame band | same new axis, lines at λ/g |
| `src/photometric/deep-field.ts:313` | colours baked by redshift grid | store against (1+z)/g |

Note the units: the `dust_diff` rows are already on the *stellar* flux scale. `units.lum_1e6_lsun_bol_to_nmgy_mpc2` must not be applied to them again (TESTED: 1e6 L☉ in gives 1e6 L☉ out).

### Stored far sky
- Bands from 0.1 to 1000 µm at 4 per octave: 54 layers. At 0.5c or less 0.2–1.3 µm needs only 12. Load the outer layers with speed.
- **Reading:** three weight rows picked by log g, times about 5 layers. Blending in logs halves the error against plain blending.
- **Lines stay apart,** one strength each; no band set can hold them.
- **Resolution moves:** ahead the map shrinks by g, so take a coarser level (footprint × g); behind it grows by 1/g and needs the sharpest.
- The microwave background is added in closed form, never stored.
- Below 0.0912 µm hydrogen makes the Galaxy opaque: behind, once 0.4 µm × g falls under that, the diffuse sky really goes dark from the blue end.

Error, mean over six real spectra (worst spectrum in brackets), `results/bands.json`:

| Speed | 3 per octave | 4 per octave | 6 per octave | 8 per octave |
|---|---|---|---|---|
| 0.1c | 5% (7) | 3% (5) | 2% (3) | 1% (2) |
| 0.5c | 9% (19) | 6% (11) | 3% (5) | 2% (3) |
| 0.9c | 22% (58) | 12% (30) | 6% (12) | 3% (6) |
| 0.9999c | 15% (37) | 9% (19) | 4% (8) | 2% (4) |

The worst case is always old stars behind dust, in the far ultraviolet, seen behind the ship where little light is left.

### Stars coming into view
At speed the front of the sky fills with stars from the side and rear, and cool ones brighten enormously. A star does not brighten for ever: once gT is well above 10⁴ K its visible light *falls* as 1/g, since the eye is then on the red tail of its spectrum. The list of drawn stars must be chosen by brightness *as seen from the ship*, so the limiting magnitude moves with direction. Take each star out of the diffuse light as it becomes a point, as `tile-cull-count.wgsl:237` does now.

### Cost (operation counts, not timings)

| Piece | Work |
|---|---|
| Boost and g, per ray or star | ~25 |
| Switches | ~10 |
| Live march | one row choice per ray, one more blend per table read (~8); **same three channels** |
| Stored sky, per pixel | ~15 fetch-and-adds over 5 layers |
| Each line on the stored sky | ~8 |
| Bubble, from the bridge | one read of a 1024-entry table; table ~55 million operations, rebuilt when speed changes |
| Bubble, from outside | ~54,000 per pixel inside its outline, or a baked 2D table |
| Point star | ~35 |

Memory: tables 98 × 331 × 16 bytes = 0.5 MB. Far sky at 2048×1024, 54 layers, half floats: 0.23 GB for 0.9999c, 50 MB for up to 0.5c.

## 6. Build table

| Piece | Exists | Missing | Inputs | Memory | Cost | Needed at | Depends on | Cheapest that looks right / better |
|---|---|---|---|---|---|---|---|---|
| Ship velocity in the camera state | camera frames, `src/rosse-core/camera.ts` | β, switches | thrust or path, clock | bytes | – | all | nested frames | β set by hand / constant-thrust flight |
| Boost in the march | ray set-up, `dust-volume-march.wgsl:826` | the 25 operations | β | 0 | 25/ray | all | – | as is; it is exact |
| Tables with a g axis | `spectra.ts:507` | the axis | SEDs, 0.1–1000 µm, already there | 0.5 MB | 8/read | above 0.01c | – | 4 rows per octave / 8 |
| Rest-band light bricks | `vt-fill.wgsl:394` | rest bands | light groups | ×4/3 | small | above 0.1c | table axis | keep 3 bands, slide as blackbodies / 4 groups |
| Boost before star culling | `tile-cull-count.wgsl` | order of steps, moving limit | β | 0 | 35/star | above 0.1c | table axis | all listed stars / choice by seen brightness |
| Far-sky store | – | all | parent galaxy | 50–230 MB | 15/pixel | holes, bubbles, distant sky | table axis | 12 bands / 54 on demand |
| Points through any map | screen mesh idea in `black-holes.md` 3.3 | all | direction map | mesh 480×270 | per star | holes, bubbles | far sky | 4 px cells / 2 px and Newton steps |
| Hole camera | `rays.py` `camera_local` | general boost (done here) | r, θ, spin, velocity | 0 | 25 | near holes | metrics job | as is |
| Bubble | – | all | v(t), wall sharpness | 16 kB | 1 read | FTL travel | far sky | bridge table / outside view |
| Delay for movers | orbits are functions of t | solve for t_e | paths | 0 | 2–4 path evaluations | planets, pulsars, ships | closed-form paths | one correction step / to convergence |
| Exposure over 10⁸ | auto exposure exists | range, lag | – | 0 | – | above 0.9c | – | meter with lag |

**Build order:** (1) table axis, with today's redshift control as its first user; (2) boost in march and stars, with switches; (3) star choice after the boost; (4) rest-band light bricks; (5) far-sky store and points through a map, shared with holes; (6) bubble; (7) delay for movers.

No new pipeline, tree or renderer is needed.

## 7. Reference code

`photoreal/tools/objects/moving-observer/` (see its README). 30 tests: the textbook formulas, energy of a boosted uniform bath, solid angles, two boosts in a row, round outline of a fast ball, moving ship against moving ball, blackbody and line rules, all rows of the hole table, bubble laws inside and outside, mode change, stars through the mesh.

Approximate: spectra of single stars as blackbodies; dust loss without light scattered back in; band strengths of the planet's air; faint stars and galaxy shapes made up; the glare amounts.

Pictures, clips and the marked list of target features: branch `cloud/moving-observer-images`. The shared `cloud/glow` tool had not been pushed, so `camera.py` holds its own glare and film.

## 8. Weakest points

1. No outside source was read in full.
2. The galaxy, sky dust and planet are stand-ins made for these pictures, not the engine's own models. The first 8,785 stars are real.
3. The spectra tables begin at 0.1 µm. X-rays from hot gas and stellar crowns would be seen *behind* a ship above about 0.999c; they are missing. Radio light beyond 1 mm would matter ahead above γ ≈ 900; also missing, but the microwave background outshines it there (PRIOR).
4. Light bricks in rest bands were designed, not tested.
5. Glare from the spot ahead at 0.9999c depends on wing strengths set from memory.
6. No GPU timings.

**Downloads to ask for:** the papers above, first [1], [2], [9], [10], [16]; a measured far-infrared sky; a soft X-ray sky; the published glare function of the eye.

Links: [1](https://dl.acm.org/doi/pdf/10.1145/336414.336459) · [2](https://drops.dagstuhl.de/storage/02dagstuhl-follow-ups/dfu-vol001/DFU.SciViz.2010.289/DFU.SciViz.2010.289.pdf) · [3](https://www.researchgate.net/publication/220943778_Real-world_relativity_Image-based_special_relativistic_visualization) · [4](https://doi.org/10.1109/tvcg.2010.196) · [5](https://arxiv.org/abs/physics/0701200) · [6](https://moodle2.units.it/pluginfile.php/483015/mod_resource/content/1/1.4938057.pdf) · [7](https://graphics.unizar.es/papers/Jarabo_Relativistic_CGF2015.pdf) · [8](https://arxiv.org/abs/1511.06025) · [9](https://arxiv.org/abs/gr-qc/9907019) · [10](https://arxiv.org/abs/1107.5650) · [11](https://arxiv.org/abs/1202.5708) · [12](https://www.researchgate.net/publication/24168377_Semiclassical_instability_of_dynamical_warp_drives) · [13](https://arxiv.org/abs/1502.03808) · [14](https://arxiv.org/abs/2010.08735) · [15](https://science.nasa.gov/svs/plunge-behind-the-scenes-creating-nasas-black-hole-visualization/) · [16](https://diglib.eg.org/server/api/core/bitstreams/0c7b26b2-4804-44b2-b3ff-df2380a39a23/content) · [17](https://arxiv.org/abs/2609.16180) · [18](https://eric.ed.gov/?id=EJ202033) · [19](https://www.graphics.cornell.edu/pubs/1995/SSZG95.html) · [20](https://arxiv.org/abs/2409.04296) · [21](https://forum.spaceengine.org/viewtopic.php?t=237)
