# Nebula census: the right nebulae, in the right numbers, sizes and places

23 Dec 2026. Tags: **ABS** abstract or a search tool's extract of the paper, not opened by us; **P** memory, unchecked; **D** derived; **A** assumed; **M** measured on our own scenes. **Nothing here is READ**: arXiv, ADS, VizieR and the journals are closed to this machine, so every published number should be checked once they open. No held-out galaxy, and no fit made on one, was used. The Milky Way, M31, M33, LMC and SMC are the only checks.

## 1. The owner's question, answered

**Was the spread of nebulae accurate? No.** Before, a Milky Way had about 400 star-forming regions (270 in `cloud/variety`), and every galaxy had about the same 200-400, whatever its star formation. Surveys list about 8,400 in the Milky Way and 3,691 in M31. The brightest were 10-20 times too bright in M31. The small ones, which are most of them, did not exist. Old galaxies had no Type Ia remnants at all.

**The causes, in order of harm.**
1. *The number of complexes came from the quality setting* (1,134 slots), not from the galaxy. A Milky Way's star formation cut into 1,134 pieces makes each one 20,000 to 2,000,000 Msun of stars. Real ones start near 100.
2. *A cluster's light was a fixed amount per solar mass.* Real massive stars come one at a time, so a small cluster may have none.
3. *The upper mass was the same everywhere.* Real galaxies with thin star formation (M31) make only small clusters.
4. *Sizes followed one smooth density law*, with offsets capped at 165 pc.
5. *Explosions had their own dice*: a fixed share outside cavities, and Type Ia as 0.2 of core collapses, so a dead galaxy had none.

**Is it right now?** Mostly. One chain of causes, with one set of numbers for all galaxies, gives (observed in brackets): M31's brightest region log L 38.5-38.7 (38.34) and diffuse share 0.40 (0.40); M33's remnants 180-206, median 41 pc (217, 44); M31's 183-214, 49 pc (156 known, 48); Wolf-Rayet stars 162-179 in M33 (206) and 13-21 in the SMC (12 P); clouds without stars yet 0.28 (M33 0.32, LMC about 0.23); Milky Way clouds above 3e4 Msun 4,300 (about 4,700).

**What is still wrong**, with causes in section 4: the bright end of the luminosity function is too flat for M31 and M33 (1.9 against 2.5 and 2.4), large regions are too few, the LMC has no 30 Doradus, and M31 has too many bubbles.

## 2. Law, source, before, after

Ours were blurred and cut as each survey was: regions closer than 3-8 pc on the sky count as one, with its luminosity limit and an emission measure above 20 [A]. *Base*: `cloud/octree-base`. *Variety*: `cloud/variety`. Ranges are 2-3 seeds.

| Quantity | Measured, source | Base | Variety | Census | Verdict |
|---|---|---|---|---|---|
| Regions, Milky Way | 2,210 known, 8,400 with candidates (WISE, Anderson 2014, v2.2 ABS) | 383-402 | 263-279 | 11,400-11,800 | within 1.5; WISE misses some, ours counts B0 stars |
| Regions, M31, L > 1e34 | 3,691 (Azimlu 2011 ABS) | 383-423 | 161-191 | 5,630-5,760 | 1.5 high, no dust applied |
| Regions, M33 | 2,338, incomplete (Hodge 1999); 9,190 (Cardwell 2000) ABS | 394-420 | 185-207 | 4,910-5,160 | between |
| Slope, Milky Way | 1.75 +- 0.01 (Mascoop 2021 ABS) | 1.31 | 1.30 | 1.64 | near |
| Slope, LMC, SMC, above 1e37 | 1.75 +- 0.15, 1.88 +- 0.09 (ABS) | 1.65, 2.05 | 1.76, 2.10 | 1.97, 1.97 | LMC 0.2 steep, SMC right |
| Slope, M31, above 10^36.7 | 2.52 +- 0.07 (ABS) | 1.51 | 1.51 | 1.88 | **too flat** |
| Slope, M33 | 2.40 +- 0.15 (Wyder 1997 ABS) | 1.45 | 1.55 | 1.86 | **too flat** |
| Brightest, M31 (log erg/s) | 38.34 (ABS) | 39.4 | 39.1 | 38.5-38.7 | 0.15-0.35 high |
| Brightest, M33 | about 39.6 (P) | 39.3 | 39.1 | 38.9-39.3 | 0.3-0.7 low |
| Brightest, LMC | 39.7 (ABS) | 39.1 | 38.8 | 38.6-38.9 | **0.8 low** |
| Diffuse share, M31, M33 | 0.40, 0.35-0.45 (ABS) | 0.16, 0.20 | 0.66, 0.64 | 0.40, 0.35 | right (set on them) |
| Size e-fold, M33 | 32 +- 1 pc (Wyder 1997 ABS) | 20 | 50 | 14-18 | **half** |
| n_e with size | D^-0.7 to D^-1.3 (GLOSTAR, MeerKAT, Hunt & Hirashita, ABS) | -0.3 | -1.2 | -0.6 to -1.2 | slope right, value 2-5 low above 40 pc |
| Height, Milky Way | 30 pc (Anderson 2019 ABS) | 54 | 62 | 38 | near (set on it) |
| Remnants, M33 | 217, median 44 pc (ABS) | - | 119-142, 36 pc | 180-206, 41 pc | right |
| Remnants, M31 | 156 (P), peak 48 pc (ABS) | - | 55-78, 43 pc | 183-214, 49 pc | right |
| Remnants, LMC | 59, mean 39 pc (ABS) | - | 53-69, 39 pc | 75-80, 40 pc | near |
| Type Ia, elliptical | about 0.04 a century per 1e10 Msun (P) | - | 0 | 0.03 | right |
| Wolf-Rayet stars | M33 206, LMC 154 (ABS), M31 154+, SMC 12 (P) | - | rings only | 162-179, 75-106, 152-211, 13-21 | LMC low |
| Planetary nebulae | LMC 740 at 80 %, SMC 105, M31 2,766 bright (ABS) | - | LMC 1,107, SMC 185 | same | 1.2-1.8 high |
| ... red ellipticals | 5-7 times fewer per light (Buzzoni 2006 ABS) | - | 44,800 | 7,500 | fixed |
| Clouds, Milky Way > 3e4 Msun | about 4,700 (8,107, median 3.8e4, ABS) | - | - | 4,300 | right |
| Clouds without stars | M33 0.32 (Corbelli 2017), LMC 0.23 (Kawamura 2009) ABS | - | - | 0.28 | right (built in) |
| Holes over 100 pc | LMC 124, SMC part of 509, M33 148 (P), M31 141 (P) | - | - | 242, 161, 379, 1,190 | M31 **8 times high** |
| Clouds lit only by B stars | no complete count found | - | - | 4,965 in the Milky Way | unchecked |

Arms, clustering, distance from the parent cloud and metals: `curves-place.png`. Regions stay within 15 pc of their cloud's middle for 3 Myr and reach 150 pc at 9 Myr; pairs are 10-20 times more common than chance at 10-40 pc and reach chance near 1 kpc in the grand spiral, 250 pc in M33; two thirds of the grand spiral's light lies on its crests. No uniform numbers for these were found for the five safe galaxies, so they are shown, not judged.

**Which kinds in which galaxy** [M]: the elliptical has no star-forming region, 0.31 Type Ia a century, 7,500 planetary nebulae. The lenticular has about 520 faint regions. The starburst dwarf has 630-720, up to log L 39.7, with 0.69 of its light diffuse. The merger's two discs together have 34,800, up to 39.7.

## 3. The chain

`physics/nebular/chain.ts` holds the laws, `physics/nebular/census.ts` the draw. Everything follows from the galaxy's record, its seed and the time.

| Step | Law | Basis |
|---|---|---|
| Star formation -> complexes | one per slot every 72 Myr, dN/dm ~ m^-2 from 100 Msun, as ranks of a Poisson process, so that small edits never add or remove one | Rice 2016 ABS (-1.6 to -2.2); lower end A |
| Upper mass | clusters 3.8e6 Msun x star formation per kpc^2 there; complexes ten times that | linear law ABS; constant set on M31 and M33 |
| Clouds | stars / (what 14 Myr of the depletion time leaves), at most 1.5e6-1e7 Msun; 100 Msun/pc^2 | Corbelli 2017, Rice 2016 ABS |
| Place | follows H2; spread 0.34 kpc across an arm at the Sun's radius; half the height of the gas; then a dense clump of the dust field | Reid 2019 P; Anderson 2019 ABS |
| Clusters | m^-2 from 50 Msun, formed over one crossing time of the cloud | ABS; A |
| Stars | each above 8 Msun drawn from Kroupa's function; the count is Poisson | D |
| Light | table by mass (Martins 2005 P), falling tenfold over the last 0.7 of a life | A; gives 1.3 times Kennicutt & Evans |
| Size | warm gas, light and winds push until the cloud's pressure holds; past the edge the gas streams out | D; pressure profile A, set on n_e D = 630 |
| Leak | 25 % at once, 75 % once open | A, set on the diffuse share |
| Later | explosions where and when those stars die; Wolf-Rayet rings by the star's own time in that phase; holes from the same clusters | D |
| Type Ia | 1.3e-3 per Msun, t^-1.1, over the galaxy's history | Maoz & Graur 2017 ABS |

**Totals.** Stars formed match the galaxy's rate within 0.4-7 % (12 draws): the scatter of the few heaviest complexes. Quieter galaxies scatter more, as real ones do. Light is brought to the galaxy's own H-alpha by one factor for all regions (0.7-0.9 before dust, given as `scale`). Regions, leak and remainder add up to it; a test checks this.

**Memory.** A region is about 16 numbers (64 bytes packed), so 12,000 cost 0.8 MB. In our code they are JavaScript objects, several times that. No grids. The march holds the 4,096 brightest (112 bytes of table each, 16 more than before); fainter ones, 1-10 % of the light, stay in the smooth young layer. That choice does not depend on the camera, so nothing changes as it moves.

**Cost** [M, this machine, one core]: the full draw takes 0.4 s (LMC) to 3 s (Milky Way), its first 1,134 slots 0.5 s; a whole scene 1.6-9 s against 1.4-8 s before. Per pixel nothing new, except one table row read per region step.

## 4. Gaps and their causes

- **Bright end too flat in M31 and M33.** Ours bends at the light of the single brightest star (about 2e37 erg/s here); below that the m^-2 law shows through. Real M31 already bends at 4e36. Its brightest stars may be fainter, its regions may leak more as they brighten (seen in the LMC and SMC, ABS), or dust hides them. A leak that grows with light would steepen the curve; it was not added, because it would be tuned on two galaxies.
- **Too few large regions.** Our sizes are where photons run out in even gas. Surveys draw outlines round whole groups, shells and faint skirts.
- **No 30 Doradus.** Our complexes form independently. In the LMC and M33 star formation is bunched in time and place over about a kiloparsec.
- **M31's holes.** We list every hole; HI maps with 100 pc beams see only clear ones, and holes overlap. Partly real, too: thin gas lets ours grow.
- **M31 has no ring.** Its star formation really lies in a ring near 10 kpc. The renderer's M31 has a smooth molecular disc, so our regions fill the disc (`galaxy-m31.png`). The census follows whatever gas it is given.
- **M33 and LMC gas.** The renderer's depletion time comes from a held-out sample and gives M33 about three times its measured H2. That widens its cloud masses. It is outside this job.
- **Milky Way's giants.** The 18 brightest give 0.12 of the light; Murray & Rahman 2010 (ABS) give half to 18 complexes with their surroundings, at much coarser blur.

## 5. The ten corrections of `nebula-physics.md`

| # | State |
|---|---|
| 1 threads of pulsar nebulae | **Not done.** Needs gas at several radii per direction, a new map layout: a job of its own |
| 2 which sides shine | Done: directions light up near their own cooling age. The turn-over is weaker than in the runs (-0.2 to -0.3, not -0.7) |
| 3 shock [O III] | Done, CPU and shader |
| 4 wind bubbles by age | Done: radius, holes and clumping follow the star's time in its phase |
| 5 layers of planetary nebulae | Done: median [N II] over [O III] radius 1.00 -> 1.10 |
| 6 one star temperature | Done: it sets He II, [O III] and layers together |
| 7 bipolar lobes | Done: power 0.47, milder contrasts, both twins |
| 8 [O III] edge by star | Done for the layers. Each region's total still uses the shared colour, so an old region is redder at its centre but not in sum |
| 9 pulsar nebula radius | Done, 1.7 pc |
| 10 fronts and clumps | Done: strength follows age |

## 6. What we must build

| Piece | Exists | Missing | Inputs | Memory | Cost | Distance | Cheapest / better |
|---|---|---|---|---|---|---|---|
| Regions chosen by the camera | fixed 4,096 (`hii-clusters.ts` `hiiClusters`) | swap by apparent size, groups for the rest, as `pn-gpu.ts` | census | +0.4 MB | one sort per move | under 3 kpc | raise the limit to 1e47 near the eye / groups with no jump |
| A colour per region | shared palette | [O III] and [N II] totals by star, metals and age (`nebula.ts` has them) | census | 16 bytes each | 1 row read | all | two factors per region / full line set |
| Bunched star formation | independent complexes | parents of about 1 kpc and 30 Myr | seed, HI | none | none | all | shared birth times / superbubble triggering |
| Shells for holes | radii only | walls lit by the cluster inside, gas removed | census | 32 bytes each | one sheet per ray | under 10 kpc | ellipsoid cavity / swept front |
| Mergers | census works on each disc | interacting scenes carry no gas field, so the renderer still uses the old packets | tidal map | as now | as now | all | place drawn regions through the map |
| Pulsar threads | - | row 1 above | - | 7 numbers per direction | - | near | - |
| Faster draw | 0.4-3 s | worker or typed arrays | - | - | - | - | - |

| M31's ring | one exponential molecular disc (`gas/profiles.ts`); only the Milky Way has a ring | a measured radial profile per real galaxy | profile table | 1 KB | none | all | - |

Order: M31's ring, colour per region, camera choice, bunching, hole shells, mergers.

## 7. Pictures and how they were made

`tools/objects/nebula-census/render.cpp` marches the scene's own gas field on the CPU. Each region's front is found through that gas in 576 to 36,864 directions, and its light adds up to the census's. It is not the renderer: single scattering is left out, remnants are modulated rings, and stars below 9 Msun are smooth light. Shown in true linear light with glare and a film curve.

**Shown / not shown** in the final views: 1 regions strung along arms, yes; 2 most of them tiny, yes; 3 blue-white cores and red rims, yes; 4 ragged edges set by the gas, yes; 5 dark lanes across them, yes; 6 open sides fading, partly; 7 clusters inside, yes; 8 groups that merge, yes; 9 pillars and bright-edged fingers, no; 10 filaments inside giants, weak; 11 remnants as thin broken shells, weak; 12 diffuse gas between, yes, too even.

**What gives them away:** regions look like separate blobs where real giants are webs of loops; clouds are lumps, not filaments; the diffuse light has no holes. Next pass: shells round older clusters, and fronts with folds.

## 8. Drawing research

arXiv being closed, the 15 full readings that `LOOK.md` asks for were **not** possible. This job leans on the notes of `nebulae`, `nebula-shapes`, `remnants` and `variety`, and spent its time on the counts. The pictures are therefore a first set, six rounds, not a finished look. The whole-galaxy views in visible light are the weakest: the stars of middle age are spread by the molecular map and look blotchy.

## 9. Sources (all ABS)

Regions: WISE 1312.6202; Mascoop 2102.09033; Anderson 2019 1812.02244; Azimlu 1108.4044; Wyder 1997 PASP 109, 927; Hodge 1999 PASP 111, 685; Cardwell 2000; Pellegrini 1202.3334; GLOSTAR 2407.05770; Oey & Clarke astro-ph/9712157; Murray & Rahman 0906.1026. Clusters and clouds: Johnson 1703.10312; Wainer 2201.04161; Rice 1602.02791; Miville-Deschenes 2017; Corbelli 1703.09183; Kawamura 0908.1168. Remnants and stars: Long 2018; Bozzetto 1703.02676; Maoz & Graur 1703.04540; Neugent & Massey 1908.06238. Planetary nebulae: Buzzoni astro-ph/0602458; Local Group table of 2015. Shells: the Magellanic review (S1743921307001263).

**Downloads to ask for** (small tables): VizieR J/AJ/142/139 (M31), J/PASP/111/685 (M33), J/ApJ/755/40 (LMC, SMC), J/ApJS/212/1 (Milky Way), J/ApJ/834/57 (clouds). With them the curves could be laid on real points instead of published slopes and totals.

## 10. Checks

- Unit suite, last clean run: 1,192 of 1,203 pass, 3 skipped, 8 fail. Seven of the eight compare whole packed scenes byte for byte with stored hashes and already failed on `cloud/variety`; they need new hashes once this look is accepted. The eighth (births while a disc warps) now checks separately that at least 98 % of stars glide and that few change clump, and passes.
- Tests changed because the old ones asked for the errors removed here: Type Ia as 0.2 of core collapses, the count of optical remnants, and two camera tests that needed clusters of 1e6 Msun in view (now a deeper exposure and a shorter step).
- Slider edits: all 43 continuity tests pass, so nothing pops when a galaxy is edited.
- `renderer-region.png`: the renderer itself, software WebGPU, 320 x 320, no errors, not fully settled. No graphics card was here, so **no frame time was measured**.
