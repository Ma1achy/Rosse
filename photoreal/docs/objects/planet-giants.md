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
