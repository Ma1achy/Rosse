# Disc elements: what accretion discs are made of, and what that does to their light (23 Dec 2026)

Extends `black-holes.md` (BH) and `compact-objects.md` (CO). Code: `photoreal/tools/objects/disc-elements/`. Pictures: branch `cloud/disc-elements-images`. Not here: disc shape, turbulence and look (`cloud/disc-volume`), galaxy-wide abundances (`cloud/elements`), molecules and table formats (`cloud/molecules`).

**Labels.** SECONDHAND = seen in a search extract, not in the paper · DERIVED = computed by the reference code, can be re-run · PRIOR = from memory, check before use. **No paper could be opened** (arxiv.org is outside this machine's network), so nothing is READ.

## Main results

1. **By eye, composition hardly shows.** For feeds that really occur, a bright disc changes by under 0.15 mag and by a colour step of 0 to 2 (about 2 is the smallest a careful viewer notices side by side). Only rock-like or supernova debris goes further: up to 0.26 mag and a step of 1 to 6 (DERIVED).
2. **The surface model matters more than the feed.** Using a plain blackbody for the surface is wrong by typically 0.1 to 0.4 mag (0.55 at worst for carbon-oxygen, more for rock) in visible light, for every feed. A 20 kB table brings that to 0.05-0.06 mag RMS (worst 0.2).
3. **Ultraviolet: 0.1 to 0.5 mag. X-rays: 0 to about 1 mag**, by edges of C, O and Fe, strongest for holes of 10⁵ to 10⁶ solar masses, whose discs peak right at those edges.
4. **Lines are where composition is written.** An iron line of 150 eV for solar gas falls to 7 eV for a carbon-oxygen disc (DERIVED; published: more than ten times weaker). Hydrogen lines vanish in helium discs. Seeing either needs a spectrograph or an X-ray telescope.
5. **A normal camera sees lines in two cases:** quasars and quiet white-dwarf discs, whose emission lines shift colour by a step of 3 to 7. Through a narrow Hα filter (30 Å) a quiet hydrogen disc is about 3.7 times brighter; a helium disc shows nothing extra.
6. **Composition does change behaviour:** a helium ring must stay about twice as hot as a hydrogen ring to avoid outbursts (DERIVED 15,800 K against 8,100 K). That decides which discs flare, and so is visible in time.
7. **Hot discs stay mixed; cold ones do not.** Turbulence mixes ions 10⁶ to 10¹² times faster than they sink. In cold, dusty discs, grains settle and ices sort elements by radius.

## 1. What feeds the disc

Mass fractions are in `feeds.py`. They are recipes; real objects scatter by 2 to 10 in the trace elements.

| Feed | Where | Recipe | Evidence |
|---|---|---|---|
| Hydrogen-rich companion | most X-ray binaries and cataclysmic variables | solar, or 1/100 solar in old clusters | solar values PRIOR |
| Galactic-centre gas | active nuclei | 3 × solar metals, N × 9 | Quasar broad-line gas: at least 2-4 × solar from (Si IV+O IV)/C IV, more from N V/C IV, which may be biased [1][2]. Milky Way centre: 0.7 of giants within ~1 pc metal-rich [3]. SECONDHAND |
| Helium white dwarf | AM CVn stars, short-period X-ray binaries | He 0.98, C and O turned into N | He lines, high N/C, no O in one eclipsing system [4]. SECONDHAND |
| Stripped helium star | the same, other history | He 0.80, C 0.14, O 0.045 | weak or absent N points to it [5]. SECONDHAND; mix PRIOR |
| Carbon-oxygen white dwarf | ultra-compact X-ray binaries | C 0.48, O 0.49 | missing iron line, strong O VIII at 18 Å, O/Fe over 10 × solar [6][7]. SECONDHAND |
| Torn-apart star | tidal disruption | H 0.55, He 0.44, N × 8, C ÷ 6 | N III] and N IV] strong, C III] missing; C III]/N III] ~100 × below quasars [8]. SECONDHAND |
| Planet or asteroid | around white dwarfs | bulk rock: Fe 0.33, O 0.30, Si 0.16, Mg 0.16 | Ca II triplet double-peaked, also O I, Mg I, Mg II, Fe II [9]. SECONDHAND; mix PRIOR |
| Supernova fallback | young neutron stars and holes | He to Fe, oxygen-led | no disc of this kind has a measured mix. PRIOR |
| Neutron-star merger | seconds to days | heavy r-process elements | grey opacity 20-30, 3-5, 1 cm²/g for electron fraction under 0.20, 0.25-0.35, 0.40 [10]. SECONDHAND |
| Newborn star | 10⁶ to 10⁷ yr | solar, split into gas, grains, ices | section 2.6 |

**Which hole can take which feed.** A white dwarf is swallowed whole by holes above roughly 10⁵ solar masses, an ordinary star above roughly 10⁸ (PRIOR). So a helium or carbon-oxygen disc round a 10⁸ hole does not exist. The code draws any pairing; the engine must not.

**Mixing (DERIVED, `settling_over_mixing`).** Time to mix one scale height, over time for iron to sink through it: 2×10⁻¹² (white-dwarf disc), 5×10⁻⁷ (10 M☉ hole), 5×10⁻¹² (quasar disc), at α = 0.1. **One composition per disc is right.** Exceptions: grains, h_dust/h = √(α/(α + St)), 0.1 for St = 0.1 and α = 10⁻³; a merger or fallback disc whose feed changes with time; accreted layers *on* a white dwarf, which do sort.

## 2. What it does to the smooth light

### 2.1 Method
`plasma.py` solves ionisation of 12 elements and adds scattering, free-free, bound-free (959 levels), H⁻ and He⁻. `atmosphere.py` solves a patch of surface in hydrostatic and radiative balance with scattering at 5 angles. `grid.py` does this for 9 feeds × 56 temperatures (5000 K to 10⁷ K) × 3 gravities. **Every cell radiates σT⁴ to 3%** (tested). An early version broke this by up to 5.7 times for cool carbon-oxygen gas and faked a brightening of over 1 mag. Keep that test.

Approximations, worst first: thermal populations only; iron's line forest is one smooth hump tuned to a remembered height; edges of heavy ions good to a factor ~2; no Compton energy exchange; convection as a cap on the temperature slope; no molecules.

### 2.2 Opacity
| Source | Effect | Size |
|---|---|---|
| Electron scattering | 0.2(1 + X): helium and heavier gas scatters 0.6 × as much, so the Eddington limit is 1.7 × higher | exact |
| Free-free, bound-free | sets the depth light comes from; edges at 13.6, 24.6, 54.4 eV, then C, O, Fe | dominates below ~10⁵ K |
| Iron hump, 1.8×10⁵ K | real; can hold up quasar discs that otherwise collapse [11]. Here 2-3 × scattering for solar, more for 3 × solar | height PRIOR |
| H⁻ | hydrogen discs below ~8000 K. Helium and C/O gas goes clear there, so a real cool disc of these is partly **see-through** and its light depends on its column, not only on T | needs the disc's column |
| r-process | 1 to 30 cm²/g | section 1 |

### 2.3 Colour correction
Hot scattering surfaces look hotter than they are. Without Compton exchange our solar surface gives f = 2.05 at 5×10⁶ K; the fit in BH 1 gives 1.4 to 2. **The engine table therefore takes the published law above 2×10⁶ K** and keeps only our *ratio* between feeds. The present code in `compact-objects/disc.py:39` uses one curve for all feeds; it is close enough for X-rays, and in visible light the errors are like those of a plain blackbody.

### 2.4 Edges and limb darkening
- Hydrogen shows a Balmer jump near 3650 Å, just outside the eye's range, so mainly a U-band effect. Helium shows none (tested).
- The Lyman edge is deep in our spectra (up to ×10 at white-dwarf temperatures). Published non-thermal models make it much weaker, and Compton scattering smears it in hot discs [12]. **Do not trust our light just above 13.6 eV.**
- Limb darkening: grey surface matches the exact solution to 2%. The engine stores one linear coefficient per window.

### 2.5 Outbursts
`stability.py` solves the vertical structure of a ring (α = 0.1, 10¹⁰ cm, 1 M☉).

| Feed | Coldest hot state, T₊ | Published | Hottest cold state, T₋ |
|---|---|---|---|
| hydrogen (solar) | 8100 K | 6900 (PRIOR) | 5900 K |
| helium | 15,800 | 13,100 [13] (SECONDHAND) | 10,300 |
| carbon-oxygen | 8600 | unstable too [14] | 5600 or cooler |
| rock | 5700 | - | 4400 or cooler |

Ours are 18-21% high for both checked cases, the ratio is right (1.95 against 1.90). **Scale by 0.84 before use.** The bottom ends for C/O and rock are where our curve stops, not measured limits. Rule: a disc is steady if its outer edge is above T₊, always cold if all of it is below T₋, and flares otherwise. X-ray heating from the centre removes the instability [13].

### 2.6 Cold outer discs
`cold.py`: freezing temperatures from binding energies, for a passive disc round a Sun (DERIVED; energies PRIOR except CO).

| Ice | Freezes at (10¹² cm⁻³) | Radius |
|---|---|---|
| water | 168 K | 2.4 au |
| ammonia | 103 | 7.7 |
| carbon dioxide | 74 | 17 |
| CO on water ice / pure | 37 / 24 | 88 / 217 |
| nitrogen | 21 | 314 |

A published model puts water, NH₃, CO₂, CO at 3.2, 12, 17 and 206 au [15] (SECONDHAND): same order, within 1.6 times. Freezing raises C/O in the gas outward. Silicates go near 1500 K, which sets the bright inner rim in the near infrared. By eye, ice lines show at most as a change of dust brightness; the colour belongs to scattered starlight. Band shapes come from `cloud/molecules`.

## 3. Lines

**Rule: a line is never part of the smooth table.** The smooth table is sampled at a few energies; a narrow line would be missed or flicker as g changes. Lines are a list per disc, and each hit adds strength × g⁴ × (camera response at g·E₀)/E₀.

### 3.1 Iron K and reflection
- Energies: 6.40 keV (neutral to Fe XVII), 6.70 (Fe XXV), 6.97 (Fe XXVI), Kβ 7.06 (PRIOR).
- `reflect.py` throws X-rays at a cold slab. Strength for slope 1.9, seen from the pole (DERIVED):

| solar | 3 × solar | 1/100 | helium | helium star | carbon-oxygen | evolved star | rock | fallback |
|---|---|---|---|---|---|---|---|---|
| 151 eV | 152 | 20 | 139 | 35 | **7** | 147 | 213 | 110 |

Published: 150 eV, up to 190 with later abundances [16]; carbon-oxygen weaker by more than ten, helium near nominal [6] (SECONDHAND). All three reproduced. Metals above solar add almost nothing, because everything else absorbs more too. In a *bright* carbon-oxygen source, above log L_X ≈ 37-37.5, the oxygen is ionised and the iron line should return [6]; this is not modelled.
- Reflected light peaks at 20-45 keV for solar gas and moves up to 50-100 keV for carbon-oxygen.
- **Shape** (`ironline.py`, exact rays and g): at 30° with emission ∝ r⁻³ both spins have a blue horn at 6.7 keV. The red wing ends at 4.0 keV for spin 0 and runs on to 1.6 keV for spin 0.998 (1% points). At large radius g matches the formula of Fabian et al. (1989) to 1%.

### 3.2 Visible and ultraviolet
**Dark lines** from a thick surface (`visiblelines.py`, thermal, Å of missing light, DERIVED):

| Feed | 12,000 K | 20,000 K |
|---|---|---|
| hydrogen | Hβ 13, Hγ 12, Hα 8 | Hβ 6, He I 4471 0.9 |
| helium | He I 4471 2.0, 5876 1.2, Mg II 4481 3 | He I 4471 3.5, 5876 1.9 |
| carbon-oxygen | C I 9094 4 | C II 4267 4.5, O II 4650 0.8 |
| rock | Ca II H+K 15, Mg II 4481 10, Si II 6355 4 | Si II 6355 2, Mg II 4481 3 |

**Bright lines** come from thin gas, heated gas and winds. They are taken from observation, not computed: `EMISSION` in the same file, all PRIOR (quasar Hα 195 Å, Hβ 46, Mg II 32, C IV 25; quiet hydrogen disc Hα 80; quiet helium disc He I 5876 40). Hα width falls with orbital period and is larger for black holes than white dwarfs [17]. Torn-apart stars swap carbon lines for nitrogen ones.

**Double peaks.** A turning disc gives two peaks at ± v_K(outer edge) sin i. Tested to 6% for thin and thick lines.

**Winds.** Blue-shifted dark lines of Fe XXV and Fe XXVI appear in the soft state of binaries seen near edge-on, and hardly ever otherwise [18]. Rule: draw only if soft state and inclination over ~60° (angle PRIOR), depth a few tens of eV (PRIOR).

## 4. When can it be seen?

Whole-disc change against the solar feed, seen at 55° (DERIVED, `discs.py`). Colour step = Lab distance at equal brightness.

| Rank | Effect | Visible | Colour step | Other bands | Seen with |
|---|---|---|---|---|---|
| 1 | Real surface instead of blackbody, any feed | 0.1-0.4 mag | - | - | eye |
| 2 | Bright lines, quiet white-dwarf disc | 0.03 | 7 (H), 3 (He) | ×3.7 in an Hα filter | careful eye, camera with filter |
| 3 | Bright lines, quasar | 0.03 | 5 | dominate narrow bands | careful eye, camera |
| 4 | Rock or fallback debris | 0.1-0.26 | 1-6 | UV up to 0.65 | careful eye, but such discs are faint |
| 5 | Helium for hydrogen | 0.06-0.13 | 0-2 | UV 0.0-0.24, X 0-0.5 | spectrograph |
| 6 | Carbon-oxygen for hydrogen | under 0.1 | 0.3-2 | X up to 1.2 at 10⁶ M☉; iron line gone | X-ray telescope |
| 7 | 3 × solar for solar | 0.02-0.03 | under 0.5 | X 0.2 at 10⁶ M☉ | spectrograph |
| 8 | Torn-apart evolved star | 0.01 | 0.2 | N lines for C lines | ultraviolet spectrograph |
| 9 | Iron K line | none | none | 2-10% bump at 5-7 keV | X-ray telescope |

**Lines at rank 2 and 3 are the only true "chemistry by eye", and their strengths are remembered values.** Outburst behaviour (2.5) is visible over days to years.

## 5. In the engine

### 5.1 Smooth light
One surface patch is **a blackbody of a changed temperature and dimness**, fitted in each of three windows:

    I(E, μ) = w · B(E, f T) · (1 − u + uμ)/(1 − u/2)
    seen with frequency ratio g:  I_obs(E) = w · limb · B(E, g f T)        (exact, since g³B(E/g, T) = B(E, gT))

| | |
|---|---|
| Table | ln w, ln f, u for 5 mixes × 56 temperatures × 3 gravities × 3 windows (visible, ultraviolet, X-ray) |
| Memory | **20 kB** as rgba16float, 6.7 kB if only visible |
| Per disc hit | 2 filtered reads (two mixes), one blackbody colour read, about 25 multiply-adds, 2 exponentials |
| Per volume sample | the same (w, f) may scale the source function, but then set u = 0: the march makes its own limb darkening. **Never apply both.** |
| Error, visible | 0.05-0.06 mag RMS, worst 0.2; at g = 0.6 or 1.4, 0.06-0.14 (rock 0.26) |
| Error, ultraviolet, X-ray | 0.06-0.09 and 0.04 RMS in total band light; colour inside the band is much worse (0.2-0.6), so no use for X-ray spectra |
| Feeds off the corners | helium star 0.10, evolved star 0.06, fallback 0.12, 1/100 solar 0.16 mag RMS |

Code: `engine.py` has the builder, the error measure, WGSL text and `weights()`, which turns any composition (such as numbers per hydrogen from `cloud/elements`) into weights over the five corners: solar, 3 × solar, helium, carbon-oxygen, rock.

**WGSL outline** (full text in `engine.WGSL`; not compiled or run):

    let s = disc_skin(feed, log10(T), gravity, window);            // 2 texture reads, mix
    let L = blackbody_rgb(g * s.f * T) * s.w * limb(s.u, mu);
    for each line l of the disc: L += l.strength * pow(r, -l.q) * g*g*g*g * band_rgb(g * l.e0) / l.e0;

This is small beside bending the ray (700 to 2700 operations, CO 3.3).

### 5.2 What we must build

| Piece | In our code now | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Surface light by feed | one hand-made f(T), `compact-objects/disc.py:39`; no disc in the renderer | GPU copy of the 20 kB table | T, gravity, g, μ, feed | 20 kB | 2 reads, ~25 ops per hit | disc larger than a pixel | disc-volume, a blackbody colour table (the renderer has none; `compact-objects/units.py` has) | solar column only (0.05-0.25 mag wrong for others) / full table |
| Feed chooser | nucleus is a share of r light, `src/photometric/scene/populations.ts:80`; O/H at a radius, `physics/gas/metallicity.ts:18` | rule from parent to feed: companion type, orbital period, hole mass, nuclear O/H | parent, seed | 4 numbers per disc | CPU, once | always | elements, compact-objects population | by class / with stellar evolution |
| Line list | narrow lines of the nucleus, `physics/gas/agn.ts:52` | disc lines: E₀, strength, q, width | feed, state | 32 B × ≤ 8 | ~10 ops per line per hit, only if in the band | eye: quasars, quiet white-dwarf discs; else X-ray and narrow bands | camera band response | whole-disc colour offset / per hit with g |
| Iron line and reflection | none | strength per feed (9 numbers), hump curve | feed, X-ray light | under 1 kB | one line entry, one curve read | X-ray views only | hot corona | cold slab / ionised grid |
| Outburst switch | hand-set 10% and 2% limits (CO 4) | T₊, T₋ by feed | feed, inflow, outer radius | 8 numbers | CPU | light curves | population | table 2.5 × 0.84 / full disc model |
| Far disc | none | whole-disc colour from the same table, so near and far agree | as above | 3 numbers per disc | CPU sum, 160 rings | under a pixel | nested frames | this |
| Ice lines and grains | `physics/dust/`, `abundances.ts` for normal dust | radii and shares by ice | T(r), C/O | 6 numbers | CPU | newborn discs | molecules, discs-systems | step at each line / smooth |

**Build order:** (1) blackbody colour table and solar skin with disc-volume; (2) feed chooser and the other four corners; (3) far-disc sum and match; (4) hydrogen and helium emission lines for quasars and quiet white-dwarf discs; (5) outburst switch; (6) X-ray set: iron line, reflection. Stop after (4) if only the eye matters.

### 5.3 Interface for other jobs
- **disc-volume:** `discs.light(feed, energies_eV, T, gravity, mu)` gives reference intensity; `Table.coeff(...)` the fast one. `gravity` is log₁₀ of net surface gravity, less 3 log₁₀(T/10⁵) above 10⁵ K; `g_coord` estimates it. A gravity wrong by a factor 10 costs typically 0.04-0.08 mag in visible light, at worst 0.29.
- **metrics:** we need only g, r and μ per hit.
- **elements:** pass numbers per hydrogen to `engine.weights`. That job's table is typed from Asplund 2021, ours from 2009; solar O and Fe differ by under 15%.
- **molecules:** takes over below 5000 K. Until then the skin fades to a blackbody at 3500 K, which is a placeholder and not physics.

## 6. What renderers usually get wrong
From memory and from the sources of BH and CO; no new review was made here. Orange discs whatever the temperature. RGB multiplied by a power of g. One colour correction for all bands. Lines baked into a few-sample spectrum. Composition as a tint: **do not add one.** The honest result is that helium, carbon and hydrogen discs look nearly alike.

## 7. Tests
`cd tests && python3 -m unittest test_surface test_lines` (build the grid first). Blackbody limit; exact grey limb darkening; scattering-slab flux; σT⁴ in every cell; ionisation of pure hydrogen; Kramers law; iron hump; hardening; no Balmer jump in helium; composition weights; g rule; face-on line energies; diskline at large r; edges of the profile for spins 0 and 0.998; reflection strength, hump and edge; cross-section against the published solar fit (12%); double peaks; critical temperatures; ice lines; mixing.

**Not a true check:** profile edges are compared with remembered ranges, because no published curve could be opened. The iron hump is tested against the value it was tuned to.

## 8. Weakest points
1. No paper read in full; line strengths of bright lines and the iron hump are PRIOR.
2. Thermal populations: the ultraviolet edges and line cores are wrong in detail.
3. Cool helium and carbon-oxygen discs are partly clear; the table assumes an opaque one.
4. Reflection is from cold gas only.
5. Around 10⁵-10⁶ K, brightness wiggles by ~0.1 mag from edge to edge. In close views of helium discs this shows as faint broad rings. Real discs would blur them; treat them as model noise.
6. Rock at 10⁵ K is up to 0.9 mag off a blackbody, entirely from the guessed iron hump.
7. WGSL and operation counts are on paper only.

**To ask for:** access to arxiv.org; the OPAL or OP opacity tables for the five corner mixes; the XILLVER reflection grid including its C/O version; the Vanden Berk (2001) line table.

## Sources
All SECONDHAND through search extracts. **1** 2204.03335 · **2** astro-ph/0612610 · **3** Do et al. 2015 and Feldmeier-Krause et al. 2017, as quoted in 1802.08270 and 2009.02335 · **4** 2306.13133 · **5** 1212.5312 · **6** Koliopanos et al. 1302.2070, 1404.0617, 2001.00716, 2001.00713 · **7** Madej et al. 2014 (search result 1403.1432, number not confirmed) · **8** 1708.03548, 1601.03331 · **9** Manser et al. 1511.02230, 1607.08158, 1101.3946 · **10** Tanaka et al. 1906.08914; 2501.13286 finds up to ~1.5 × more · **11** Jiang et al. 1601.06836, 2006.08657 · **12** Hubeny et al. astro-ph/9705085, astro-ph/9804288, astro-ph/9911317, astro-ph/0105507 · **13** Lasota et al. 0802.3848 · **14** Menou et al. astro-ph/0102478, astro-ph/0111565 · **15** snow lines and binding energies: 1611.00741, 1907.10647, 2212.14529 and others in one search · **16** George & Fabian 1991 and Matt et al. 1997, as quoted in astro-ph/0004366, astro-ph/9707082, astro-ph/0112179 · **17** 2506.13765 · **18** Ponti et al. 2012 as quoted in 1409.3224 and later papers. Line shapes: Fabian et al. 1989, Laor 1991 (PRIOR), 2004 comparison astro-ph/0402199. Hardening: 1809.05134 (fit as given in BH 1).

**Held-out care.** No banned galaxy was used or looked up.
