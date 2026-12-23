# Ringed giants

23 Dec 2026. Joins `planet-giants.md` (planets) with rings. Code: `photoreal/tools/objects/ringed-giants/`. Pictures: branch `cloud/ringed-giants-images`.

**Labels.** READ, ABSTRACT, SECONDHAND, DERIVED, PRIOR as in the shared rules; OURS is a choice of our own. **Paper, agency and image sites were refused by this session's network, so nothing was READ in full and no photograph could be opened beside our pictures.** SECONDHAND means a web-search summary of the named source. LOOK.md asks for 15 rendering sources read in full: not met. Comparison with real pictures is from captions and memory (PRIOR), and that is the weakest part of this work.

**Who owns what.** `cloud/rings-small-bodies` had pushed nothing when this began, nor when it ended. The ring model here (`ringmodel.py`, `slab.py`) is built to be taken over by that job: a ring system is only sheets of arrays. The planets are `planet-giants`' own: its flow, its paint and its solved air columns are called, not copied. Three small edits to its maps are in `saturnmap.py`, in a form that can move into `giants.paint`.

## 1. Rules used

| Rule | Value | Basis |
|---|---|---|
| C ring | 74,491-91,975 km, depth 0.05-0.35 | SECONDHAND, PDS ring table |
| B ring | 91,975-117,500 km; inner part (to 99,000) 1.1-1.5; the third part nearly opaque | SECONDHAND, PDS table; Nicholson 2019 (arXiv 1907.06980) for the third |
| Cassini Division | 117,500-122,050 km, depth 0-0.2 | SECONDHAND, PDS |
| A ring | 122,050-136,770 km; Keeler gap 136,487-136,522 | SECONDHAND, PDS and Cassini tables |
| Encke gap, plateaus, names and places of narrow gaps, resonance places | in `ringmodel.py` | PRIOR |
| D ring | 1e-5 to 1e-3 | SECONDHAND, PDS |
| F ring core | peak depth 0.43 on average in 2005-2008 | SECONDHAND, Albers 2012. Ours is 0.24 |
| Particles | a few cm to 10 m, falling as a power law; sheet tens of metres thick or less | SECONDHAND, Cassini reviews |
| Particle light | strongly backward; B brightest, C darkest; 7 % carbon-like matter in 93 % ice fits the spectrum | SECONDHAND, Ciarniello; Spilker, EPSC 2011 |
| Dense rings at high phase | darker than the classical layer, because they are so thin | SECONDHAND, Porco 2008 |
| Opposition surge | sharp, near zero phase | SECONDHAND, French 2007 |
| Uranus: outer ring | 51,149 km, 20-96 km wide, eccentricity 0.0079, depth 0.5-2.5 with most at the narrow end | SECONDHAND, NASA and PDS |
| Uranus: alpha, beta | 44,718 and 45,661 km, 8.5 and 9.5 km, depths 0.4 and 0.3 | SECONDHAND, PDS |
| Neptune: Adams ring | 62,933 km, 15 km, 0.003; arcs near 0.1 | SECONDHAND, NASA and PDS |
| Neptune: arcs today | Fraternite and Egalite steady, Liberte and Courage nearly gone | SECONDHAND, arXiv 2110.12669. We draw the 1989 state |
| Rings to 0.6 au, 37 of them, gap at 0.4 au | reading of the J1407 eclipse; about 200 times Saturn's | SECONDHAND, Kenworthy & Mamajek 2015 |
| Rings of rock inside the ice line | allowed; a rock ring sits closer in | SECONDHAND, Schlichting & Chang 2011 |
| A ring round Earth 466 million years ago | proposed from 21 crater places | SECONDHAND, Tomkins 2024 |
| Young rings from a torn moon | proposed for Saturn | SECONDHAND, Wisdom 2022; Teodoro 2023 (arXiv 2309.15156); arXiv 2603.14088 |

## 2. How rings are drawn

| Source (all SECONDHAND unless said) | Method | Good | Wrong or costly | Taken |
|---|---|---|---|---|
| Spencer, SwRI, ring rendering page | one-dimensional mask turned round the axis; shadow painted black | simple | one Sun angle | radius table only |
| Whigham 2011, planetary rings | one strip, colour ramp, noise by adaptive density | cheap; names the far-field shimmer | no light transport | averages over the pixel, done exactly |
| Porco et al. 2008; Salo & Karjalainen 2003 | rays traced through simulated particles | the truth for dense rings | hours | sign and size of the thinning effect |
| Tiscareno 2010 (arXiv 0911.3161) | wakes as a few numbers | closed form | not opened | leaning streaks, azimuth change |
| French et al. (arXiv 1007.0349) | Hubble brightness against tilt and phase | - | - | surge |
| Cassini natural-colour releases | red, green and blue filters | true colour | exposure differs by picture | cream and gold, greyer A ring |
| Cassini backlit mosaics PIA08329, PIA17172 | many frames, exposure and colour adjusted | shows E and G rings | not one honest exposure | the view; ours says its exposure |
| Cassini equinox pictures (Daphnis waves, PIA11571) | - | relief of the sheet | - | not drawn yet |
| Elite Dangerous, forum and talks | sprites far, rocks near | real time | users report pops | what to avoid |
| Rumpelnik 2020, TU Wien | smooth level change for terrain | - | about ground | fade by size on screen |
| Tessendorf 2002, deep particles | very many particles with self-shadow | - | offline | fog for the unseen share |
| Schafhitzel; Elek | planet air in real time | - | no rings | - |
| Baum & Code 1953 | light bent at a planet's edge | closed form | PRIOR | soft edge of the planet's shadow |

**What drawn rings get wrong:** even stripes; the same look on both sides; black, hard shadow; no change with phase; planet not visible through them; the ring's shadow missing or sharp; colour ramp shimmer far off; rocks that pop in.

## 3. How it works

1. **Sheets.** Depth, particle brightness at eight wavelengths and dust share against radius, 1.2 km apart for Saturn. Measured edges, seeded fine structure, trains of waves that tighten outward from their resonances.
2. **Light in a sheet.** First-order light uses the exact slab factor with a power-law phase curve (exponent 3.09, PRIOR, Dones 1993) and a surge for boulders, and a strongly forward curve for dust. Later orders come from `slab.py`, which solves the scattering integral for each depth and albedo; they are cut to 0.7 (OURS) because real rings are only a few boulders thick.
3. **Averages, not samples.** For each view these are stored as running sums along the radius, for 14 eye heights. Any span is then averaged exactly with two reads. This is why thin gaps neither shimmer nor vanish. Uranus's rings are far under a pixel and still keep their true light.
4. **Planet's shadow on the rings.** Bending in the edge air spreads the light (Baum & Code), haze takes some (OURS), and the star's disc blurs it. No step anywhere.
5. **Rings' shadow on the globe.** Same table along the star's direction, averaged over the pixel and the star's disc. Bands curve because the globe is a true ellipsoid.
6. **Ringshine and planetshine.** Ring light on the globe, and globe light on both ring faces, are summed over small grids and read smoothly.
7. **Globe.** `globe.py` bakes the weather once to a map and stores the light of each air column by phase, so any camera can use it. The day's edge keeps the solver's own twilight curve.
8. **Near the plane.** `boulders.py`: eight sizes from 4 m to 1.6 cm, each with a seeded grid. A boulder is drawn once it is about a pixel wide; until then its share stays in the fog.
9. **Sky.** Stars by true counts, colours and light. **In the pictures the sky is exposed 40 times longer than the planet**, and this is the one departure from a single exposure: at an honest exposure only a few stars show beside a sunlit planet.

