# How air is drawn: review of sources

23 Dec 2026, for `planet-air`. **No paper could be opened: this session's network refuses every paper, journal, agency and picture site.** Only search summaries were available. So nothing here is READ. ABSTRACT: a search summary quoting or describing the source itself. SECONDHAND: another source describes it. PRIOR: memory. DERIVED: our own test. No photograph could be opened either: comparisons with the real sky rest on written descriptions, published numbers and memory, and should be repeated with pictures side by side.

## Sources

| # | Source | What it does | Cost reported | Weakness | What we take |
|---|---|---|---|---|---|
| 1 | Nishita et al. 1993, 1996 | sphere, single then two orders of scattering | - | dark twilight (PRIOR) | shells, optical-depth table |
| 2 | Preetham 1999 | fitted daytime dome | very low | poor at low sun and high haze (ABSTRACT, through 4) | nothing |
| 3 | Bruneton & Neyret 2008 | all orders in 4D tables, ground to space | 5 s to fill on an 8800 GTS (ABSTRACT, earlier review) | large tables, refill when air changes | geometry; "one air for every view" |
| 4 | Hosek & Wilkie 2012 | dome fitted to a brute-force spectral solution, with ground albedo, turbidity 1-10 | low | ground only, no twilight; authors say use 8 instead (ABSTRACT) | each wavelength handled alone |
| 5 | Elek & Kmoch 2010 | spectral tables for air and water (ABSTRACT) | not found | - | more than three wavelengths |
| 6 | Bruneton 2017, eight clear-sky models | tests against measured skies (9) and libRadtran | - | fewer simplifications give better results (ABSTRACT) | judge by light and colour separately |
| 7 | Bruneton's 2017 code notes | adds ozone, tests; says near-spectral result at a fraction of the cost (ABSTRACT) | - | - | small number of bands is enough if chosen well: tested here |
| 8 | Wilkie et al. 2021, Prague model | fitted radiance and attenuation, any height, after sunset, polarisation (ABSTRACT) | data file, size not found | Earth only | targets: twilight and finite distance |
| 9 | Kider et al. 2014 | measured sky spectra at 81 points a time (ABSTRACT) | - | numbers not reachable | the data to ask for |
| 10 | Hillaire 2020 | small tables; later light as an isotropic geometric series | iPhone 6s to PC (ABSTRACT); a third-party port quotes 0.036 ms for a 64 x 64 sky table on a GTX 1060 (SECONDHAND) | dark in thick air; 11-23 % off at low sun on Earth (DERIVED) | table layout, sky table for reflections |
| 11 | Hillaire 2016, Frostbite | sky, cloud and air in one march | - | - | energy-keeping step |
| 12 | Unreal sky atmosphere | ozone as a tent at 25 km, half-width 15 km (SECONDHAND) | - | three bands | - |
| 13 | Haber, Magnor & Seidel 2005 | twilight with molecules, haze, water, refraction | under 2 hours a dome; four orders for 1 % (ABSTRACT) | offline | number of orders; ours needs 6-7 sweeps |
| 14 | Guimera et al. 2018 | air that varies by place and season (ABSTRACT) | offline | - | haze and ozone as inputs of the record |
| 15 | Schneegans et al. 2024 | Bruneton's tables with true Mie phase functions; Mars checked with Pathfinder radiances (ABSTRACT) | a few reads a pixel | - | tabulated phase functions are what make Mars blue |
| 16 | "Interactive Visualization of Atmospheric Effects for Celestial Bodies", arXiv 2010.03534 (2020) | real-time air of other planets; near the ground dust outweighs molecules (ABSTRACT) | - | - | Mie above Rayleigh on Mars |
| 17 | Zaragoza thesis 2023 | four chosen samples in place of dozens (ABSTRACT) | - | - | we find the same number independently |
| 18 | Engelhardt & Dachsbacher 2010 | shafts by epipolar samples | "real time" (ABSTRACT) | one light | alternative to our shadow-height map |
| 19 | Chen et al. 2011 | shafts from rectified shadow maps | 55 frames/s (ABSTRACT) | - | 1D search along light |
| 20 | Sadeghi et al. 2012 | rainbows from non-round drops, checked against Mie (ABSTRACT) | offline | - | ours uses round drops: right up to about 0.5 mm |
| 21 | Laven 2003; Greenler 1990 | rainbow, glory, corona from Mie; halo geometry | - | - | check values: 42, 22 degrees |
| 22 | CIE 146:2002; Vos & van den Berg 1999 | eye glare against angle, valid 0.1-100 degrees (ABSTRACT) | - | coefficients PRIOR | our glare law |
| 23 | Spencer et al. 1995 | glare in pictures (PRIOR) | - | - | glare from true brightness |
| 24 | Lange, Rozanov & von Savigny 2023 | ozone makes about 2/3 of the zenith blue at sunset, little when the sun is high (ABSTRACT, confirming Hulburt 1953) | - | - | test of our twilight |
| 25 | Lee & Hernandez-Andres 2003 | purple light needs both low and high haze (ABSTRACT) | - | - | stratospheric layer in the record |
| 26 | Lee 2015 | Belt of Venus and dark segment, measured: segment close in colour to the sky above it, most vivid at modest haze (ABSTRACT) | - | - | target for the antitwilight |
| 27 | Mishchenko, Lacis & Travis 1994 | leaving out polarisation costs more than 10 % in molecular air (ABSTRACT) | - | - | reproduced: `polar.py` |
| 28 | Ehlers et al. 2014 | Mars's blue glow is forward scattering, not Rayleigh (ABSTRACT) | - | - | true phase functions |
| 29 | NASA/JPL on Curiosity's sunset, sol 956 | blue stays near the sun (ABSTRACT) | - | width not stated | target |
| 30 | NASA Earth Observatory limb pictures | orange-red low layer from haze, pale then blue above; ash layers at 20-25 km (ABSTRACT) | - | - | target for the limb |
| 31 | Huygens DISR papers | Titan: haze depth about 4.5 at 531 nm, sky smooth to 0.2 % (ABSTRACT) | - | our record has about 7.5: see design | target |
| 32 | Venera photometers | 6,900 and 10,500 lux, orange light (ABSTRACT, NASA memorandum) | - | - | target |

## What gives a drawn sky away, and the cause

1. **Grey sky, white sun disc with no glow.** The sun is a million times brighter than the sky; without glare from its true brightness and a long film shoulder it is only a dot.
2. **Three habit wavelengths** (440, 550, 680 nm): colours are off by 8 units on average and by up to 50 at low sun (3 is just seen; DERIVED).
3. **Later light treated as isotropic:** the sky near a low sun is wrong by a third to a half (DERIVED).
4. **Haze as a grey veil.** Real haze has a layer top, a size, and shadows in it.
5. **Straight sunlight.** Without bending and without the width of the sun, dusk starts a few minutes early and the ground's shadow has a hard edge.
6. **Sea as a mirror of one direction.** A wave field has a spread of slopes; the horizon then reflects sky from 10-30 degrees up and is darker than the sky above it, which breaks the ruled line.

## Target list, and what is shown

| Feature | Shown in our views |
|---|---|
| Glow at the horizon, paler and warmer than overhead | yes |
| Colour of ranges changing with distance, blue in shade, pale in sun | yes |
| Shafts and hill shadows in haze | yes, modest |
| Earth's shadow with a pink band above | yes |
| Blue hour, from ozone | yes |
| Purple light after an eruption | yes |
| Flattened sun, green rim | yes |
| Halo at 22 degrees, sundogs, parhelic circle | yes |
| Rainbow with dark band and second bow | first bow clear, second faint |
| Glory | yes, faint |
| Valley fog | soft, no billows |
| Layered limb, red to blue arc | yes; layers thinner than photographs suggest |
| Blue sunset on Mars | yes |
| Stars dimmed and reddened low down | yes |
| Sun with real glare | yes; no lens star |
| Smoke and dust skies | yes, without plumes |

## Searched, not found
Measured twilight brightness against depression angle; error figures of Bruneton 2017; size of the Prague data; angular width of Mars's blue glow; frame times for epipolar shafts. One search, for haze size tables, was refused by the search tool, so haze sizes are PRIOR.
