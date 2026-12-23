# Planet air, clouds and weather

23 Dec 2026. Reference code: `photoreal/tools/objects/planet-atmospheres/`. Pictures: branch `cloud/planet-atmospheres-images`.

**Labels.** READ: full text opened. ABSTRACT: search text attributed to the paper itself. SECONDHAND: another source quotes it. DERIVED: our arithmetic or test. PRIOR: from memory. OURS: a choice of our own. **arXiv, journal and project pages were refused by this session's network, so nothing is READ.** Numbers marked PRIOR or SECONDHAND need one look at the source before they are frozen into a shader.

## 1. Recommendation in short

1. **Clear air and global haze:** two small tables per planet, solved once: star transmittance, and the mean and flux of all multiply scattered light. The march reads them. This is Hillaire's layout with a better closure: it stays right in thick air, where his turns black (section 3).
2. **Weather:** one function of place, time and seed. It traces each parcel back along a divergence-free wind for a limited age and reads its origin there. Two overlapping generations with fresh seeds hide the renewal. The same code gives Earth's fronts and Jupiter's festoons (section 5).
3. **Clouds:** density filled into the one octree's bricks from the weather map, eroded by body-keyed noise, lit by the tree's own shadow bricks plus a fitted multiple-scattering sum (section 4).
4. **Far away** the planet is a point whose light is the disc integral of the same tables, so approach has no pop (section 8).

## 2. Clear air: what must be included

| Effect | Rule | Basis |
|---|---|---|
| Rayleigh | sigma = 24 pi^3 / (lambda^4 N^2) x ((n^2-1)/(n^2+2))^2 x King factor, per gas | textbook, PRIOR; air at 0.55 um 4.49e-31 m^2 (DERIVED) against 4.51e-31 (PRIOR) |
| Any composition | refractivity, dispersion, King factor and mass per gas; hydrostatic column with falling gravity | PRIOR table of ten gases in `optics.py` |
| Aerosol | Lorentz-Mie on a gamma size distribution, tabulated once | code matches three published Mie cases to 5 digits (DERIVED against PRIOR values) |
| Ozone | Chappuis band, 300 Dobson units at 22 km; makes twilight blue | PRIOR |
| Methane | bands at 0.543, 0.619, 0.727, 0.79, 0.862, 0.889 um | Karkoschka 1998 and Karkoschka & Tomasko 2010 are the sources to load (ABSTRACT); our table is PRIOR |
| Sodium, potassium | broad 0.589 and 0.768 um wings in hot giants | shape OURS |
| Star | solar table, or Planck for others; join to `cloud/stars-close` spectra later | PRIOR; gives 133,400 lux at 1 au, usual value about 133,000 (DERIVED) |
| Refraction | n - 1 follows density; rays bend by about 0.5 degree at Earth's horizon | section 7 |
| Polarisation | left out. Scalar light is wrong by up to about 10 % in thick Rayleigh air | PRIOR |

**Seen by wavelength**

| Band | What air, cloud and weather do |
|---|---|
| Gamma, X-ray | Air is opaque; it glows. Cosmic-ray gamma rays from the limb; brief gamma flashes above thunderstorms; auroral X-rays at Earth and Jupiter; stellar X-rays scattered by the disc |
| Far ultraviolet | Hydrogen Lyman-alpha glow and escaping gas; auroral H2 bands on giants; O and N2 bands on Earth |
| Near ultraviolet | Ozone cut-off below 0.31 um; dark markings on Venus; Rayleigh haze hides surfaces |
| Visible | This document's main subject |
| 0.7 to 5 um | Water, CO2 and methane bands: a planet turns from bright to black within a band. Venus's hot lower air shows through windows at 1.0, 1.7 and 2.3 um on the night side; Titan's surface shows at 0.94, 1.6 and 2 um; Jupiter's deep heat shows at 5 um through gaps in the cloud |
| 5 to 100 um | Thermal glow: cold cloud tops, warm clear air, ozone at 9.6 um, CO2 at 15 um. A cloud is bright in the day's visible and dark here |
| Millimetre, radio | Ammonia and deep temperature on giants; lightning whistlers and static; auroral radio bursts below 40 MHz from Jupiter; synchrotron belts (not weather) |

## 3. Clear air: methods compared

| Method | Tables | Cost | Right where | Wrong where |
|---|---|---|---|---|
| Nishita 1993 and similar | transmittance | single scattering per pixel | thin air, high star | dark twilight, dark horizon |
| Bruneton & Neyret 2008 | 4D, 32 x 128 x 32 x 8, 8 MB at 16 bits (ABSTRACT); another source says about 50 MB in total for one planet (SECONDHAND) | 5 s to fill on an 8800 GTS (ABSTRACT); a few reads per pixel | every order, sphere, from space | table step at the horizon (PRIOR); must refill if the air changes |
| Hosek-Wilkie, Preetham | fitted, ground only | very low | Earth by day | not a planet: no height, no other air |
| Bruneton 2017 review | - | - | finds fewer simplifications give better accuracy (ABSTRACT) | - |
| Hillaire 2020 | 256 x 64 transmittance, 32 x 32 multiple scattering, 192 x 108 sky, 32^3 aerial (SECONDHAND) | made to run from iPhone 6s to PC (ABSTRACT); times not found here | thin air | thick air: later orders treated as isotropic and local |
| Schneegans et al. 2024 | Bruneton's tables with Mie phase functions | as Bruneton | Mars dust; still short of the blue sunset glow (ABSTRACT) | memory |
| **Ours** | 128 x 37 transmittance (two depths), 48 x 37 x 3 moments | one-off solve, then a march with 2 table reads a step | thin and thick, any height | closure error in table below |

**Our closure.** All light scattered more than once is described by its mean J and its flux vector F at each height and star angle. The source is albedo x (J + 3 g F.w) for travel direction w. A linear solve (GMRES) sums every order of scattering, including the ground. Light scattered once keeps its exact phase function. The forward peak is moved into the beam (f = g^2), and drawn itself with 0.35 of its own depth, a value chosen by test.

<!--ERRORS-->

**In our march.** Air is one new primitive kind: concentric shells with a closed-form chord, so no bricks are used for it. Colour rides on the march's existing bands (`Light` in `dust-volume-march.wgsl:116-134`). Aerial view needs no extra table: ground, clouds and air are samples on one ray.

## 4. Clouds

**Types.** Heights are altitude or pressure; optical depth is at 0.55 um. PRIOR unless marked.

| Cloud | Where | Particles | Depth | Shape |
|---|---|---|---|---|
| Stratus, fog | 0-2 km; fog touches the ground | water 5-10 um | 5-30 | flat sheet, soft cells |
| Stratocumulus | 0.5-2 km | water 10 um | 5-20 | closed and open cells, 10-60 km |
| Cumulus | base 0.5-2 km, 1-5 km tall | water 10 um | 10-60 | cauliflower, flat base |
| Cumulonimbus | base 1 km, top at the tropopause, 10-17 km | water below, ice above | 100-1000 | towers, anvil downwind |
| Altocumulus, altostratus | 2-7 km | mixed | 2-20 | rolls, sheets |
| Cirrus | 6-15 km | ice 20-60 um, albedo near 1; halo at 22 degrees | 0.1-3 | hooked filaments along the shear |
| Mars | dust to 40 km and above; water ice at 10-40 km; CO2 ice above 60 km | dust 1.5 um; radii of 1.2 to 1.8 um are in use (SECONDHAND) | 0.3-1; storms 3-10 | convective, streaky |
| Venus | main deck 48-60 km, haze above | 75 % sulphuric acid; about 1 um at the top, 3-5 um below (SECONDHAND) | about 30 | smooth, streaks only in ultraviolet from an unknown absorber (SECONDHAND) |
| Titan | haze to 300 km and above; methane cloud at 10-40 km | fluffy organic aggregates | 7 at 0.5 um (ABSTRACT); 8 at 0.55, 2.7 at 1.08 um (ABSTRACT) | shell, polar hood |
| Jupiter, Saturn | ammonia near 0.8 bar, ammonium hydrosulphide 2.3 bar, water about 6 bar (SECONDHAND); red haze above, down to 0.2 bar in the Great Red Spot and 0.7 bar elsewhere (ABSTRACT) | ice about 1 um; coloured haze | 5-20 | bands, vortices, plumes |
| Uranus, Neptune | methane haze near 1-2 bar, deep layer below 5-7 bar, ice at 0.2 bar on Neptune (ABSTRACT); haze about twice as thick on Uranus (SECONDHAND) | methane ice, organic haze | 1-5 | faint bands, white streaks, dark spots |
| Hot giants | silicate dominates from about 950 to 2100 K, organic haze below (SECONDHAND) | magnesium silicate; iron forms slowly (ABSTRACT) | 0.1-10 | night side and western edge |
| Brown dwarfs | silicate deck sinks out of view near 1300 K | as above | | bands and patches |

**Which cloud forms.** Compare the temperature profile with the condensation curve of each species; the base is where they cross, the thickness about one scale height times sedimentation efficiency. Curves to load: Visscher, Lodders & Fegley (not found here).

**Light.** Water droplets have albedo 1 to a part in 1e5 and g = 0.86, so a visible cloud needs tens of scatterings. Single scattering looks like dark smoke. Options:

| Method | Cost per sample | Error |
|---|---|---|
| Path tracing | hundreds of steps per path | the truth (`cloudlight.py`) |
| Sum of octaves (Wrenninge 2013; Frostbite 2016) | one shadow read, 3-8 exponentials | small with fitted constants, large with the usual 0.5, 0.5, 0.5 |
| Diffusion on the light bricks | an iterative solve per brick update | best for thick towers; later |

The light bricks already hold a shadow depth per light group (`dust-volume-march.wgsl:199-206`), so the star is one more light group with its shadow cap at the planet.

**How others draw them.** Guerrilla's Nubis line: a 2D weather map, height profiles by type, Perlin-Worley noise eroded at the edges, a 2 ms budget in 2017 (SECONDHAND); voxel clouds for flight in 2023 (ABSTRACT). Costs of the 2023 version were not found. Frostbite 2016: energy-conserving step integration, a multiple-scattering octave sum (SECONDHAND).

**What procedural clouds usually get wrong**
- Texture painted on a sphere: no height, no shadow, no limb.
- One noise at one scale everywhere: real cover is organised by jets, fronts and convection. Perimeter dimension 1.35 +- 0.05 from 1 to 1000 km; number falls as area^-2 in count per area, near a constant slope over 6 decades (SECONDHAND: Lovejoy 1982; Wood & Field 2011).
- Fixed texture sliding round, or a flow map that pulses each time it resets.
- Clouds grey underneath by paint, not by depth.
- Gas giants as straight stripes plus one oval; no shear, no eddies wrapped by the jets.

## 5. Weather as a function of place, time and seed

**Wind.** Streamfunction psi on the sphere, wind = up x grad(psi), so nothing piles up. Three parts:
1. *Jets.* Width from the Rhines scale L = pi sqrt(U / beta), beta = 2 Omega cos(lat) / R. The number of jets rises with spin: exponent 0.5 in one theory and about 0.81 in later simulations (SECONDHAND: Lee 2005; Chemke & Kaspi 2015). Hadley cells narrow and weaken with faster spin (ABSTRACT: Kaspi & Showman 2015). Slow or tidally locked worlds: one broad eastward jet, hot spot shifted east by tens of degrees (ABSTRACT), and cloud under the star.
2. *Vortices.* Hashed births in slots of (cell, time), each with a track, a size, a sign, and a life. Cyclones on temperate belts, hurricanes from warm water 5 to 30 degrees from the equator, long-lived ovals on giants placed where the jet shear matches their spin.
3. *Eddies.* Curl of noise at several scales, each with its own turnover time.

**Moving without tearing or looping.** A parcel at x now was at X(x, t, age) earlier. Cover, type and colour are read at X, not x.
- *Age is limited* to one generation, so shear can stretch a pattern only as far as nature does before it dies.
- *Two generations overlap* half a life apart, each with its own seed from its index, so nothing ever repeats.
- *Weights obey w1^2 + w2^2 = 1.* The noise fields are independent and Gaussian, so their weighted sum has the same variance at all times. The threshold comes after the sum. Cover, contrast and power therefore do not pulse.
- *Small scales live shorter:* life ~ size^(2/3), as in turbulence.
- Zonal bands and long-lived ovals are not in the noise: they are read from the origin latitude and stay.

**What falls out.** Tracing the polar front's latitude band back through a cyclone gives the comma cloud, warm and cold front and dry slot, without drawing any of them. Tracing a belt edge through eddies gives festoons and curls.

| Event | Rule | Basis |
|---|---|---|
| Hurricane wind | Holland profile, radius of strongest wind 45 km, sharpness B = 1.31 | ABSTRACT, Willoughby & Rahn 2004 |
| Eye, rainbands | clear inside half that radius; log-spiral bands; cirrus shield turning outward the other way | PRIOR |
| Lightning | flashes per minute = 3.44e-5 H^4.9 over land, H cloud top in km; far fewer at sea | SECONDHAND, Price & Rind 1992 |
| Flash light | 1e5 to 1e7 J in light, under 1 ms per stroke, 3-4 strokes; diffuses to a 10 km glow at cloud top | PRIOR |
| Rain, snow | below cloud base; optical depth = 1.5 water / (density x radius); rain about 0.3 per km at 10 mm/h; snow 5-10 times more | PRIOR |
| Dust storm | Mars: local, regional, and planet-wide in about one southern summer in three; depth to 5 or more | PRIOR |
| Fog | where the ground is colder than the dew point: valleys, coasts, dawn | PRIOR |
| Saturn's hexagon | latitude 76-77 N, 100 m/s jet (ABSTRACT); wave number 6 on the jet | drawn as a stationary wave in psi |
| Jupiter | jets to 150 m/s (SECONDHAND), about two dozen, fixed in latitude | profile from PRIOR points in `giant.py` |

**Cost.** The trace is too heavy per pixel. Bake it: weather pages on a cube-sphere, refreshed as they age.

## 6. Giants, other air, aurora

- **Belts and zones** differ in cloud height and depth and in how much red haze lies above. The dyes belong to the parcel's origin latitude.
- **Colour** comes from methane (cyan to blue on Uranus and Neptune) and blue-absorbing haze (Jupiter, Saturn, Titan). Measured Jupiter Bond albedo 0.503 +- 0.012 and internal heat 7.49 W/m2 (ABSTRACT, Li et al. 2018).
- **Hot giants:** dark to blue by reflected light; the day side glows deep red to orange above about 1500 K; the night side only through its hottest gaps.
- **Escaping air:** a Parker-like wind, density ~ 1/(r^2 v), swept into a tail by starlight and wind; visible in Lyman-alpha and helium 1.083 um, not to the eye.
- **Thin exospheres:** single scattering in lines: sodium at Mercury, the Moon and Io.

| Line | Height | Strength | Basis |
|---|---|---|---|
| O 557.7 nm green | 110-120 km, life 0.7 s | aurora 1-1000 kR in classes I-IV; nightglow 250 R at 90-97 km | heights, life and glow SECONDHAND; classes PRIOR |
| O 630.0 nm red | 200-300 km, life 110 s, so quenched lower down | nightglow 60 R | SECONDHAND |
| N2+ 427.8 nm violet, N2 pink edge | near 110 km and below | 0.2-0.5 of green | height SECONDHAND, ratio PRIOR |
| Na 589 nm | 90 km | 30 R summer, 100 R winter | SECONDHAND |
| OH bands, 0.6-4.5 um | 85-87 km | 4.5 MR, nearly all infrared | SECONDHAND |
| H, H2 on giants | ultraviolet; H-alpha pale pink to the eye | up to MR | PRIOR |

One rayleigh is 1e10 photons /m2/s in a column, so radiance = 1e10 R h nu / (4 pi).

**Where.** An oval around the magnetic pole at colatitude about 17-23 degrees, wider in storms: foot of the field line that opens to the star's wind. Strength follows wind power times the magnetosphere's area. No field: patchy, everywhere (Mars, Venus). Curtains are thin sheets, 0.1-10 km, folded, tilted along the field, and drift at km/s.

## 7. Refraction, green flash, transit

n - 1 = refractivity x density. Rays curve by dn/dr. Refraction is needed in three views only: the star within a degree of the horizon, the ring in transit and eclipse, and thick air (Venus: a ray can circle the planet). Elsewhere a straight ray is used and the star's direction alone is bent, one table read.

In transit, refraction stops an Earth twin around a Sun from showing its lowest 12-14 km (ABSTRACT, Garcia Munoz et al. 2012; 12.75 km in Betremieux & Kaltenegger 2014). An M5 dwarf's planet shows almost all (ABSTRACT).

## 8. Approach

| Size on screen | What is drawn |
|---|---|
| below 1 px | point: star flux x albedo x phase law x (R/d)^2, from a table of the disc integral; plus night heat |
| 1-20 px | disc from the two air tables and mean cover per latitude; same integral |
| 20-500 px | globe: weather page, one cloud shell with height, terminator shadows |
| over 500 px | marched air plus cloud bricks |
| orbit to ground | the same, deeper bricks; noise octaves enter as they pass a pixel, each with zero mean in optical depth |
| inside a cloud | same march; near samples from the finest octaves; visibility 10-100 m |

**Keeping light.** Mean transmittance of a patch is not the transmittance of its mean cover. Store with each coarse page the cover fraction and the mean of log depth, and mix clear and cloudy columns. The disc integral then changes by the stated error, not by a jump. The planet's light is debited from its star's: reflected flux is at most 1e-4 of the star for a hot giant.

## 9. What we must build

<!--TABLE-->
