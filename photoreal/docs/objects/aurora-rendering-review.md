# Aurora: how it looks, how it is made, how it has been drawn

23 Dec 2026. Research for `cloud/planet-aurora`. Design, code and pictures: `planet-aurora.md`.

**Labels.** READ: full text opened. ABSTRACT: search text attributed to the paper or page itself. SECONDHAND: another source quotes it. DERIVED: our arithmetic or test. PRIOR: from memory. OURS: our choice.
**Limit of this review.** Papers, arXiv, journals and photo sites were all refused by this session's network. Only two project README files and one coefficient file could be opened (READ). Everything else is search text. No photograph could be opened, so the target list in section 4 rests on written descriptions and memory, and "beside a photograph" comparisons in the rounds are against that list, not against an image.

## 1. How aurora has been drawn

| Source | What makes it look good | Method | Cost | Wrong or missing | We take |
|---|---|---|---|---|---|
| Baranoski, Rokne, Shirley, Trondsen, Bastos 2000 (Pacific Graphics) and "Simulating the aurora" (JVCA) [1] ABSTRACT | colour comes from real line emission by falling electrons | electron beams dropped along the field from curved sheets; light emitted at each hit | offline | static; noise from beams | colour from deposition, never a painted gradient |
| Baranoski, Wan, Rokne, Bell 2005 (ACM TOG 24, 37) [2] ABSTRACT | folds arise from plasma motion | plasma flow equations solved by multigrid; about 1e5 beams (fragment of text) | offline | small sheets; history needed | charge-sheet flow as the cause of folds |
| Genetti's older film renderer, in Lawlor & Genetti slides [3] ABSTRACT | - | volume rendering | 10 minutes a frame at 1080p | - | the baseline to beat |
| Lawlor & Genetti 2011 (WSCG) [3] ABSTRACT | crisp curtains, correct height colours from any place, ground to space | light = 2D electron flux map x height deposition table; spline footprints wrapped by a 2D fluid; distance field to skip empty sky (3.5 times faster) | 20-80 fps; 29 fps at 8400 x 4200 on ten GTX 280 cards | one deposition function; red as sharp as green (PRIOR); no field below the footprint scale | the factoring, and skipping |
| AuroraSketcher (GitHub) [4] READ (README) | paths drawn by hand from photographs | Catmull-Rom paths, after Lawlor | falls to about 20 fps with the sky full | does not move | check: full sky is the worst case |
| Gaia Sky, Sagristà 2024 [5] ABSTRACT | flies from space to inside | march with a distance map of the footprint | real time | mirrored ghost curtains when inside the volume | test the view from inside |
| nimitz "Auroras" 2017, by way of ports [6] SECONDHAND | soft folds from sharp triangle noise | stacked planes, noise smeared over steps | about 50 noise reads a pixel (PRIOR) | sliding noise, no field, colour by height is painted | nothing but the warning |
| Godot sky shaders [7] ABSTRACT | cheap | as above, with a polar reflection | low | flat | reflection matters to the scene |
| caleblin125/aurora, WebGL 2 [8] READ (README) | no speckle: rays solved against sheets | up to 4 sheets, 3 iterations each, analytic line integral sqrt(pi) w / slope | drawn at 0.34 to 0.9 of canvas size | sheets cannot fold over themselves; gaps fixed to the screen; noise with sines | the analytic width integral; its sheets are one of our compared methods |
| Unreal "Volumetric Aurora" [9] ABSTRACT | art control | volume material | real time | not physical | - |
| Stanford CS348b project 2005 [10] ABSTRACT | bounce light from the curtain | photon map along beams | offline | static | light on ground |

**What nearly all get wrong.** (a) One height gradient for all brightness: real bright arcs reach lower. (b) Red as sharp as green. (c) Rays that slide through the curtain instead of moving with it. (d) Curtains of one height and one width. (e) No diffuse glow between arcs. (f) Rays drawn vertical, not along the field, so there is no corona. (g) A bloom so strong that the lower edge, the sharpest thing in the sky, goes soft.

## 2. What aurora is, in numbers

**Height and energy**

| Rule | Value | Basis |
|---|---|---|
| Ionisation by electrons of one energy, 100 eV to 1 MeV | Fang et al. 2010 fit in (E, column mass, scale height) [11] | ABSTRACT; the 8 x 4 table is PRIOR, checked by our energy test (closes within 9 %, 0.2-60 keV) |
| Green 557.7 nm | peak 110-120 km; life 0.7 s; quenched below about 95 km | [12] ABSTRACT |
| Red 630.0 nm | above 200 km; life 110 s; quenched by N2, O2, O and electrons | [12] ABSTRACT |
| N2+ 427.8 nm | life 70 ns: shows the electrons as they are | [12] ABSTRACT |
| Seen heights by tomography | 80-260 km; bright arcs peak lower than faint ones | [13] ABSTRACT |
| Pink lower edge | N2 red bands where green is quenched and oxygen atoms are scarce, under about 95 km | PRIOR |
| 427.8 nm | 200-250 R per mW/m2 | PRIOR |

**Brightness classes** [14] ABSTRACT: I = 1 kR, like the Milky Way, no colour; II = 10 kR, thin moonlit cirrus, colour barely seen; III = 100 kR, moonlit cumulus, clear colour; IV = 1000 kR, casts shadows. One rayleigh is 1e10 photons /m2/s in the column.

**Shape and motion**

| Rule | Value | Basis |
|---|---|---|
| Quiet arc width | 18 +- 9 km from 3126 arcs seen at 1.7 km a pixel; none near 1 km | Knudsen et al. 2001 [15] ABSTRACT |
| Finer | median 0.5-1.5 km (Partamies 2010); about 230 m by television (Maggs & Davis 1968); down to 70 m | [16][13] SECONDHAND |
| All together | widths continuous 0.7-340 km, log-normal | Yang et al. 2024 [17] ABSTRACT |
| Curls | 0.1-10 km, mostly under 10; 440 systems; 0-22 km/s; counter-clockwise from the ground in the north, one source disagrees | Trondsen & Cogger, by review [18] SECONDHAND |
| Folds | about 20 km, clockwise, 0-5 km/s, last longer | [18] SECONDHAND |
| Spirals | 20-1300 km | [18] SECONDHAND |
| Cause of curls | shear flow (Kelvin-Helmholtz) of the charged sheet | [18] ABSTRACT |
| Storm cycle | 3-4 h; growth about 1 h; expansion 1-1.5 h; surge runs west at about 2 km/s | Akasofu review [19] ABSTRACT |
| Pulsating patches | 10-200 km; 2-20 s, mean 8 +- 2 s; 85-95 km high; drift with the plasma | [20] ABSTRACT |
| Black aurora | dark gaps and curls in diffuse light, 0.5-1 km wide, turning the other way | PRIOR |

**Airglow** green near 96 km, sodium and OH near 89 km [21] ABSTRACT; 250 R green, 60 R red, 30-100 R sodium, 4.5 MR OH nearly all infrared (from `planet-atmospheres.md`, SECONDHAND); gravity waves 10-100 km long, some 5-20 % (PRIOR).

**Other bands.** Kilometric radio 50-750 kHz, up to 1e9 W [22] ABSTRACT, at the local electron gyration frequency; Jupiter to 40 MHz (PRIOR). X-rays by bremsstrahlung above 100 km. Far ultraviolet: O 130.4, 135.6 nm and N2 LBH at Earth; H2 bands and Lyman-alpha at giants.

## 3. Fields, winds and other worlds

| Rule | Value | Basis |
|---|---|---|
| Strength from heat flow | B^2 / 2 mu0 = c f rho^(1/3) (F q)^(2/3); does not depend on spin while it is fast | Christensen et al. 2009 [23] ABSTRACT; c = 0.63 PRIOR |
| Giants, brown dwarfs | B = 4.8 kG (M L^2 / R^7)^(1/6), solar units; scatter about 60 % | Reiners & Christensen 2010 [24] ABSTRACT; units PRIOR |
| Dipole or not | set by spin: slow turning gives many poles | Christensen 2010 [25] ABSTRACT |
| Earth | IGRF-13, 2025 | coefficient file READ [26] |
| Mercury | 190 nT RM^3, 479 km north, tilt under 0.8 degrees | [27] ABSTRACT |
| Jupiter, Saturn, Uranus, Neptune, Ganymede | JRM09, Cassini, Q3, O8, Kivelson coefficients | PRIOR; tilts checked: Uranus 59 [28] and Neptune 47 [29] ABSTRACT |
| Magnetopause | r0 = (10.22 + 1.29 tanh(0.184 (Bz + 8.14))) Dp^(-1/6.6) Earth radii; valid -18 to 15 nT, 0.5 to 8.5 nPa | Shue et al. 1998 [30] ABSTRACT |
| Coupling | v^(4/3) B^(2/3) sin^(8/3)(clock/2) | Newell et al. 2007; form PRIOR [31] |
| Oval edge | magnetic latitude 65.2 - 1.04 Kp | Feldstein & Starkov 1967 [32] SECONDHAND |
| Jupiter | primary arc 100-500 km wide, over 100 kR; optical power 1e10-1e11 W; many branches after dusk, one narrow arc before dawn; 245 km up | Vasavada et al. 1999 [33] ABSTRACT; Clarke & Grodent [34] |
| Io's foot | about 250 kR visible; spot from 120 x 200 km, spots thousands of km apart, tail for hours; 900 km up, scale 430 km | [35] ABSTRACT |
| Jupiter's main oval | from gas that lags the spin at 20-40 RJ, not from the wind | [36] ABSTRACT |
| Saturn | 70-80 degrees; pink low, purple at 1000-1500 km; H-alpha strongest; 2-10 kR | [37] ABSTRACT |
| Uranus | poles at +15 and -44 degrees latitude; 8.8 GW at brightest | [28] ABSTRACT |
| Mars | patches tens of km wide near 130 km over crustal fields, about 1 % of the time; first seen in green from the ground: 93 +- 13 R | [38][39] ABSTRACT |
| Red dwarf planets | wind pressure 1e3-1e4 times Earth's; magnetopause 2.2-3 radii; green line 0.1 TW steady, 1-10 TW disturbed (100 times Earth) | [40][41] ABSTRACT |

## 4. Target list

From descriptions and memory. Marked against our own final views in `planet-aurora.md`.

1. Lower edge sharp, upper edge fading over 50-100 km.
2. Bright folds where the sheet is seen edge-on, dim where face-on.
3. Rays along the field, unequal in height, brightness and spacing; stretches with none.
4. Curtains of many heights at once: near ones tall, far ones low bands at the horizon.
5. Rays meet at the magnetic zenith: corona.
6. Green body; red above, softer than green; violet and pink only at the foot of bright arcs.
7. Curls and spirals wound in the right sense, unevenly sized.
8. Diffuse glow between arcs, with stars through it.
9. Contrast of 100 or more in one frame; cores near white, colour in the fall-off.
10. Snow and water lit by the aurora; long streaks in ruffled water.
11. Quiet arc smooth and even, broad on one side; storm chaotic.
12. From orbit: thin airglow line, curtains standing on the curve of the planet, red tops, flat green carpet below.
13. Motion: folds wind up, rays run along the arc, patches blink in place.
14. Grey to a dark-adapted eye when faint, green to a camera.

## 5. Sources

1. Baranoski et al. 2000, 2003 (npsg.uwaterloo.ca, csdl.computer.org). 2. doi 10.1145/1037957.1037960. 3. Lawlor & Genetti (cs.uaf.edu, dspace.zcu.cz), slides (slidetodoc.com). 4. github.com/lun0522/AuroraSketcher. 5. tonisagrista.com/blog/2024/rendering-aurorae-nebulae. 6. shadertoy XtGGRt through gist and Godot ports. 7. godotshaders.com. 8. github.com/caleblin125/aurora. 9. fab.com. 10. graphics.stanford.edu cs348b-05.
11. doi 10.1029/2010GL045406. 12. doi 10.1186/s40623-026-02451-6 and 10.1029/2020JA028250. 13. ALIS and EISCAT_3D tomography (angeo 42, 179, 2024; doi 10.1051/swsc/2023028). 14. sws.bom.gov.au; cloudatlas.wmo.int. 15. doi 10.1029/2000GL011969. 16. arXiv 1008.2938; angeo-2018-70; doi 10.1029/2025JA033715. 17. doi 10.1029/2023JA031954. 18. Kataoka et al. 2021 (doi 10.1007/s11214-021-00796-w), Sandahl et al. 2008. 19. doi 10.1186/s40645-015-0050-9; 10.1007/s11214-017-0363-7. 20. doi 10.3389/fspas.2021.792653; arXiv 2011.09298. 21. isas.jaxa.jp 2014. 22. ntrs 19890013669.
23. doi 10.1038/nature07626. 24. A&A 522, A13; arXiv 1608.06719, 2507.13991. 25. doi 10.1007/s11214-009-9553-2. 26. github.com/IAGA-VMOD/ppigrf. 27. doi 10.1029/2012JE004159. 28. Lamy et al. 2025 (researchsquare rs-3876131). 29. ntrs 20150011017. 30. angeo 43, 835, 2025. 31. centaur.reading.ac.uk/101218. 32. doi 10.1029/2004SW000089. 33. JGR 104, 27133. 34. lasp.colorado.edu jupiter_ch26. 35. Szalay et al. 2018; Vasavada et al. 1999; arXiv astro-ph/0209070. 36. arXiv 2404.04030. 37. Dyudina et al. (arXiv 1506.00664), Melin et al., arXiv 1808.08168. 38. Schneider et al. 2021 (doi 10.1029/2021JA029428). 39. Knutsen et al. 2025 (doi 10.1126/sciadv.ads1563), EPSC2024-767. 40. Garraffo et al. 2016 (arXiv 1609.09076), doi 10.3847/1538-4357/ae976d. 41. Luger et al. 2017 (arXiv 1609.09075).

**Downloads to ask for** (sizes not checked): access to arXiv and AGU journals; Fang 2010 table; MSIS profiles; JRM33, Q3, AH5, O8 coefficients; a few hundred all-sky camera frames (THEMIS) and orbit photographs for a real side-by-side.
