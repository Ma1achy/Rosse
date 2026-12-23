# Gas and ice giants

23 Dec 2026. Builds on `planet-atmospheres.md`. Reference code: `photoreal/tools/objects/planet-giants/`. Pictures: branch `cloud/planet-giants-images`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR as in the shared rules; OURS is a choice of our own. **Paper, agency and studio sites were refused by this session's network. Nothing is READ in full.** Everything below marked SECONDHAND came through web-search summaries of the named source. LOOK.md asks for 15 rendering sources read in full: that could not be met.

## 1. Measured rules

### Winds and bands

| Rule | Value | Basis |
|---|---|---|
| Jupiter's fastest northern jet, 23.6-23.9 N | 160-163 m/s in 1979-2009, 156-159 in 2015-16, 150 just before the 2024 outbreak | SECONDHAND, EPSC-DPS2025-51 |
| Jupiter, narrow jet on the equator in Webb haze images | about 143 m/s | SECONDHAND, Berkeley release on Hueso 2023 |
| Jupiter's other jets | table in `flow.py` | PRIOR (Porco 2003 shape); one look needed |
| Saturn, narrow equatorial jet 5 degrees wide | about 420 m/s | SECONDHAND, EGU2010-5028 |
| Saturn, equator higher up (60-250 mbar) | about 100 m/s slower than at 350-500 mbar | SECONDHAND, Garcia-Melendo 2011 |
| Neptune | u = -389 + 0.188 L^2 - 1.2e-5 L^4 m/s (L in degrees), to zero beyond 75 | SECONDHAND, arXiv 2210.17389 |
| Uranus | u = 170 (0.6 sin c + sin 3c) m/s, c colatitude | SECONDHAND, same, after Hammel 2001 |
| Turbulence on Jupiter | cloud-pattern spectrum near -5/3 at low and -3 at high wavenumber; energy flatter than -3 | SECONDHAND, Choi & Showman 2011 |
| Energy | goes in near the deformation radius, moves up to the jets and down below it | SECONDHAND, Young & Read 2017 |
| Jets against vortices | deformation radius under 2000 km: vortices poleward of 15-30 degrees; over 4000 km: steady jets, weak vortices | SECONDHAND, Showman 2007 |

### Storms

| Object | Value | Basis |
|---|---|---|
| Great Red Spot | 16,000 km wide in 2017, 41,000 km in the late 1800s; wind steady while it shrinks | SECONDHAND, NASA |
| Hot spots and white plumes | between 5 and 10 N; wave with 8 to 12 around the planet; dark in sunlight, bright at 5 um; shallow | SECONDHAND, Arregi 2006, Fletcher 2020 |
| Polar cyclones | north 1 + 8, south 1 + 5; northern centre 4000 km wide, 0.5 degrees off the pole; shapes hold 1-2 years; need a shield of opposite spin | SECONDHAND, Adriani 2018, Tabataba-Vakili 2020, Li 2020 |
| Vortex count | 7222 marked in Juno images of perijoves 13-36, most white, then dark, then red; white and dark ones favour the poles | SECONDHAND, Jovian Vortex Hunter 2024 |
| Anticyclones | larger and more numerous than cyclones; they merge | SECONDHAND |
| Cloud height from shadows | white deck 20-30 km above the reddish deck; small clouds 10-20 km above the white deck | SECONDHAND, Guillot, EGU24-17351 |
| Lightning | 1e5 to 1e8 J in light, 0.061 flashes per km2 per year; older missions saw 2e8 to 1.6e10 J | SECONDHAND, Becker 2020 |
| Saturn's 2010 storm | from 1300 x 2500 km to 10,000 km north to south in three weeks, round the planet at 33-37 N, about 200 days, with an 11,000 x 12,000 km anticyclone | SECONDHAND |
| Neptune's 1989 dark spot | 13,000 x 6600 km near 20-27 S, white companion cloud | SECONDHAND |

### Light and colour

- Red comes from one dye in a thin layer on top of the ammonia cloud: particles 0.12-0.29 um, depth 0.06-0.76 at 1 um, mass 18-30 ug/cm2 (SECONDHAND, Sromovsky 2017). A later fit wants a steeper fall into the blue (SECONDHAND, Braude 2020). White clouds are fresh ammonia ice, the redder deck below is ammonium hydrosulphide (SECONDHAND, Guillot).
- Uranus and Neptune are nearly the same greenish blue; Neptune is slightly bluer because its haze is thinner. The deep blue of 1989 came from stretched contrast (SECONDHAND, Irwin 2024). Uranus's cap is brighter because it has less methane and more haze (SECONDHAND, same).
- Haze tops near 60-100 mbar on Jupiter, 50-100 mbar on Uranus and Neptune (SECONDHAND).
- Hot Jupiters: WASP-43b's hottest point lies 8-10 degrees east; its night side is cold and probably cloudy (SECONDHAND, JWST 2024).
- Brown dwarfs: cloud thickest at the equator, thinner poleward; light varies 0.5 % to a few per cent (SECONDHAND, Tan & Showman 2021).

## 2. How giants are drawn

| Source (all SECONDHAND) | Method | Good | Wrong or costly | Taken |
|---|---|---|---|---|
| Bridson 2007, curl noise | velocity = curl of noise | no pile-up, cheap | no memory, no jets, no real vortices | small scales only |
| Gaseous Giganticus | particles carried by curl noise on a sphere, offline | convincing swirls | still image; everything one scale | back-tracing instead of particles |
| jasper-r gas giant | flow map in compute, 4 M particles, 80 fps on the author's card | shows map plus advection is real-time | dot-like; no light | stored flow maps |
| Gas Giant Forge (Unity) | full fluid simulation, or painted slices with small simulations | closest to nature | cost not found | whole-planet simulation, but once, on the CPU |
| University of Tartu thesis 2025 | survey and generator | - | not opened | - |
| Vlachos 2010, water flow maps | two phases half a cycle apart, noise in the phase | cheap | pulses, repeats, stretches | two generations, weights with squares summing to 1 |
| Max & Becker; Neyret 2003 | advected textures with renewal | named the stretching problem | PRIOR | limited age by size |
| Crossfade patents | several renewal rates | - | mixing moving images ghosts | blend the flow, not the picture |
| IBFV, Jobard | noise injected while carried | constant statistics | smear along the flow | - |
| Eichstadt & Cowart, Ewald & Ingersoll | Juno mosaic moved by a measured wind | real spirals inside the Red Spot | loops | measured wind inside spots |
| Juno fly-over films | brightness used as height | real relief look | bright is not always high | height from cloud type |
| Red Spot Plunge, JPL | descent with temperature scale | sense of depth | walls invented | decks at their true pressures |
| "Jupiter Ascending" talk 2015 | listed, not opened | - | - | - |
| Pixar planets and clouds 2022 | listed, not opened | - | - | - |
| Volumetric giant, Blender forum | density volumes round a sphere | soft limb | hours a frame | volume only near the eye |
| Nubis, Frostbite, Hillaire | see `planet-atmospheres.md` | - | - | cloud light, air |

**What procedural giants get wrong:** straight stripes; one noise size everywhere; the same contrast at all latitudes; spots stuck on, without the flow going round them; every eddy turning the same way; smeared paint where shear has run too long; a hard edge; saturated orange; no height.

## 3. Design

**One stored thing: the flow.** A CPU worker solves the planet's weather layer once, from the record and the seed, and keeps the streamfunction at a few moments. Colour, cloud and height are never stored from the simulation. They are read at the place each parcel came from, traced back through that flow.

1. **Jets** from the record: measured tables for the four planets, else a rule from spin, size, heat and star light.
2. **Solver.** One moving layer over deep steady jets (Dowling & Ingersoll's reading of Jupiter; PRIOR): vorticity q = lap(psi) - (psi - psi_deep)/Ld^2 + f, carried by the flow. Small storms inject vorticity, as in Showman 2007. Drag and a slow pull to the measured jets close the budget. Spots are placed and then live by themselves.
3. **Dyes.** Three slow properties belong to the parcel: cloud thickness, height of the cloud top, amount of dye. They are functions of the latitude it came from, of storms that raised it, and of vortices that hold it.
4. **Detail.** Noise below the map's size is read at the same traced origins, so it is wrapped by the same flow. Its strength follows the map's local strain.
5. **Light.** Columns of air solved by `cheap.py` over a grid of cloud thickness and dye. Relief shades and shadows them. Near the eye the same three properties give density for a volume march.

**Motion at any time without history.** Time is cut into epochs. Each epoch's flow comes from its own seeded start, so any epoch can be made on its own. Between epochs the *streamfunctions* are blended, never the pictures: the blend is still a flow with no piling up, and nothing ghosts. Long-lived spots have closed-form tracks and appear in every epoch.

**From record to clouds** (`decks.py`). A grey temperature curve with an adiabat below, vapour curves for thirteen substances, and the make-up give each deck's base. Results (DERIVED; the curves are PRIOR):

| Planet | Decks, highest first |
|---|---|
| Jupiter (3 x solar) | ammonia 0.73 bar, ammonium hydrosulphide 2.5, water 6.2 |
| Saturn (5 x) | ammonia 1.8 bar, ammonium hydrosulphide 6.2, water 16 |
| Uranus, Neptune | methane 2.0 and 1.7 bar, hydrogen sulphide 20 and 15, water in the hundreds |
| Hot Jupiter | magnesium silicates 0.8-2.6 bar, iron 5; chromium above |
| Brown dwarf, 1350 K | silicates 0.2-0.26 bar, iron 0.4, manganese sulphide and chromium above |

Hydrogen sulphide probably comes out too deep: retrievals put a deck at 2-7 bar.

## 4. What the reference code does

| File | Does | Status |
|---|---|---|
| `flow.py`, `presets_flow.py` | solves the weather layer; jets and spots of the four giants | approximate physics, checked numerics |
| `trace.py` | traces air back, gathers dyes with a fading memory, reads noise at the origin | exact for the given flow up to its step |
| `columns.py` | solved air columns on a grid of cloud depth and dye | approximate as `cheap.py`; colours fitted |
| `giants.py`, `rings.py` | globes, moon shadows, rings, ringshine | approximate |
| `near.py` | low passes: cast shadows, raised cloud tops, perspective | approximate |
| `fly.py` | marched decks, thunderheads, canyon | approximate |
| `beyond.py` | seven worlds nobody has seen | **theoretical** |
| `bands.py` | ultraviolet to radio, aurora and lightning, a storm round Saturn | approximate, levels PRIOR |
| `light.py` | glare, film, star field | glare and film are kept apart from the light |
| `decks.py`, `validate.py`, `tests/` | cloud bases; comparison; 12 tests | - |

**Drawn, not solved.** The arms inside polar cyclones and the turn inside the Great Red Spot are helped by a drawn spiral. The Red Spot, the larger ovals and the polar cyclones are held on set tracks. The hot-spot wave and Saturn's hexagon are standing waves added to the flow. Spot colours are set by the kind of vortex. Escaping gas is drawn far brighter than it would be. The spiral drawn in the Red Spot stands still while the texture round it moves. Ringshine is a rough sum with half the star's light assumed, and is probably too strong. Views from space keep the clouds as a height field; only `fly.py` marches a volume, so the globes do not meet the rule that volumes are marched.

## 5. Checked against measurement

DERIVED with `validate.py`; measured albedos PRIOR (Mallama 2017).

| Planet | Albedo B, V, R: ours | Measured | Limb exponent at 0.44, 0.56, 0.69 um |
|---|---|---|---|
| Jupiter | .32 .40 .47 | .44 .54 .51 | .86 .98 1.03 |
| Saturn | .33 .41 .48 | .34 .50 .57 | .84 .98 1.03 |
| Uranus | .53 .45 .30 | .56 .49 .26 | .79 .76 .53 |
| Neptune | .53 .43 .27 | .56 .44 .23 | .78 .73 .49 |

- Colours of cloud and dye were adjusted by hand, so this is a fit, not a prediction. **Jupiter is still about a quarter too dark in green and blue, Saturn a sixth in green and red.** The first version was 45 % too dark; the check found it.
- Winds, day-39 mean against the input table: rms 4.4 m/s on Jupiter, 2.6 Saturn, 7.3 Neptune, 0.1 Uranus. The jets are pulled toward the table, so this shows only that storms do not wreck them. Smoothing lowers Jupiter's peak at 23.7 N well below 158 m/s.
- Storms: 437 anticyclones and 255 cyclones stronger than 0.18 f on Jupiter. More anticyclones is right; the count itself depends on the threshold and was not matched to a catalogue.
- **Turbulence does not match.** The slope of north-south energy against east-west wavenumber is near -0.1 from 8 to 40 and -4.4 from 60 to 200. The measured shape is nearer -5/3 and flatter than -3. The grid wears down small eddies; seeded eddies replace them in the pictures but not in this number.

## 6. Features to show

| Feature | Shown |
|---|---|
| Uneven belts and zones, folded edges | yes |
| Hot spots in a wave near 7 N with streaks trailing off | yes; the trailing festoons are weak |
| Red spot with hollow, inner turn and stormy wake | yes; the wake is weaker than in nature |
| Row of white ovals, brown barges | yes |
| Folded filaments at high latitude | partly; too even |
| Polar cyclones, 5 south and 8 north | south drawn; north modelled |
| Hexagon with a dark eye | yes |
| Limb darkening, blue haze edge, soft terminator | yes |
| Small clouds with shadows on the white deck | yes |
| Tawny deck seen through gaps in the white one | yes |
| Thunderheads and anvils | yes; anvils look too flat |
| Lightning, aurora | yes; no single storm lit from inside |
| Ring shadow, planet shadow, ringshine | yes |
| Pale, nearly equal Uranus and Neptune | yes |
| Storm round Saturn | about a quarter of the way round |

## 7. Faults found each round

1. Round 1: poles were smooth with dots; colours too orange; thunderheads did not rise above the deck.
2. Round 2: one-signed storms merged into a second giant spot; clearings were pale; far cloud was lost in false haze, because the ratio of two vanishing transmittances was used.
3. Round 3: clearings looked like holes full of sky; the patch ended before the horizon; small clouds looked like orange peel; no polar arms.
4. Round 4: Jupiter and Saturn far too dark against measured albedo; ring detail too weak; far worlds speckled by noise of one size.
5. Round 5: colours came right for Jupiter; the night side was drowned by glare; the Saturn storm hardly showed; Neptune's clouds looked embossed. All three were changed afterwards.

Comparison was from memory and written descriptions: no photograph could be opened in this session, so nothing was set side by side with a real picture.

Pictures were drawn over about three hours while settings changed, so a few finals (Jupiter, Saturn full, great spot) come from slightly earlier versions of the code than the last commit.

## 8. What we must build

Paths under `photoreal/src/`. Nothing here needs a second tree or a new kind of renderer.

| Piece | Exists | Missing | Inputs, seed | Memory | Cost | Needed at | Depends on | Cheapest / better |
|---|---|---|---|---|---|---|---|---|
| Flow worker (CPU) | `flow.py` | Rust or WASM port, fixed step counts | record, seed, epoch | working set about 100 MB at 2048 x 1024 | measured here in NumPy and Numba, four shared cores: about 30 s for 25 days at 1024 x 512, 330 s for 39 days at 2048 x 1024 | over 20 px | planet record | 512 x 256 / 2048 x 1024 |
| Origin pages | `trace.py` | bake to cube-sphere pages | flow frames | two generations x three ages x 8 B: 6 x 512^2 = 75 MB; 6 x 256^2 = 19 MB | per texel 112 steps x 2 reads of 16 taps, plus eddies: about 0.1 M operations; 0.16 T for 6 x 512^2, spread over many frames | over 20 px | flow | jets only / full |
| Dye pages | `trace.py` | same bake | as above | 4 channels x 1 B: 6 MB at 6 x 512^2 | with the above | over 20 px | flow | - |
| Stored flow frames | yes | half floats; keep only a sliding window | - | 1024 x 512 x 2 B = 1 MB a frame, 112 frames for 7 days = 117 MB on the CPU, fewer in jet-following frames | - | while near | flow | 6-hour frames in the moving frame of each jet |
| Colour columns | `columns.py`; air tables planned in `planet-atmospheres.md` | table over depth and dye | record | 20 columns x 43 kB = 0.9 MB | 4 columns blended: 16 reads a pixel | over 20 px | air tables | 6 columns / 20 |
| Globe shading | `giants.py` | page reads in the air primitive | pages | - | about 25 reads and 400 operations a pixel; full screen at 3024 x 1890 is 5.7 M pixels, 2.3 G operations | over 20 px | pages | no relief / slope light and shadow steps |
| Near clouds | `fly.py`; march and bricks in `photometric/volume/pool.ts:14` | fill bricks from dye pages | pages, cell address | shares the 1792-brick pool | as in `planet-atmospheres.md` | within some 1000 km | bricks, star as light group (`photometric/volume/layout.ts:115`) | one height shell / bricks |
| Rings | `rings.py` | belongs to `rings-small-bodies` | record | 8192 x 2 values | 3 reads a pixel, 1 for the shadow | all | that job | - |
| Aurora, lightning | `bands.py` | marched curtain; lit bricks | field, births | under 100 kB | 10 noise reads on oval pixels | night side | near clouds | glow shell / curtains |
| Far light | - | disc integral by phase | columns, mean dyes | 32 values a band | 1 read | under 20 px | columns | mean colour / turning light curve |

**Not built in the reference code:** blending between epochs, the shared planet record and wind field (their branches are not pushed), cube-sphere pages, and the hand-over from height shell to volume. The design covers them, but no test does.

**Twenty planets near.** Only the nearest needs the large solve. The rest take 512 x 256 maps. At 16 times fewer cells and longer steps that is a few per cent of the work (an estimate from counts, not a timing).

**Same on every machine.** Births come from one generator per day; each pixel and row is worked out alone. The solver gives the same bits for one thread and three (tested on one machine). Across machines the port must avoid fused and reordered arithmetic and ship its own sine and cosine. The NumPy version does not guarantee this.

**Build order**
1. Record to jets, decks and dye table; one solved column set; latitude stripes with limb darkening.
2. Flow worker at 512 x 256, origin and dye pages, two-generation noise. Largest visible gain.
3. Relief, shadows, spots; hexagon and hot-spot waves.
4. Epoch blending, with a test for steady variance across the join.
5. Far-light curve; rings and shadows.
6. Bricks near the eye; hand-over from shell to volume.
7. Aurora, lightning, thermal glow, far worlds.

## 9. Sources

All through search summaries, none opened. **Measurements:** EPSC-DPS2025-51 (north jet outbreak); Hueso et al. 2023 (Webb jet), through a Berkeley release; Porco et al. 2003 and the BAA jet list (named only); Garcia-Melendo et al. 2011 and EGU2010-5028 (Saturn winds); arXiv 2210.17389 (Uranus and Neptune wind fits); Choi & Showman 2011 (arXiv 1301.6132); Galperin et al. 2014; Young & Read 2017; Showman 2007; Adriani et al. 2018; Tabataba-Vakili et al. 2020; Li et al. 2020; Brueshaber et al. 2019 and Hyder et al. 2022 (arXiv 2206.08475); Jovian Vortex Hunter (arXiv 2408.04772); Guillot et al., EGU24-17351; NASA on the Red Spot and PIA24298; Becker et al. 2020; Sayanagi et al. (arXiv 1611.07669); Fletcher et al. 2020 (arXiv 2004.00072); Sromovsky et al. 2017 (arXiv 1706.02779); Braude et al. 2020 (arXiv 1912.00918); Dahl et al. (arXiv 2012.06740); Mallama et al. 2017 (arXiv 1609.05048); Irwin et al. 2024 (MNRAS 527, 11521); NASA on Neptune's dark spots; arXiv 2406.10207 and 2406.03490 (WASP-43b); Tan & Showman 2021 (arXiv 2101.04417). **Drawing:** the table in section 2.

**Downloads to ask for:** reading access to arXiv, NASA image archives and the SIGGRAPH history site; the wind tables of Porco 2003 and Garcia-Melendo 2011; the Karkoschka spectra; the Vortex Hunter catalogue; Visscher and Morley condensation curves.
