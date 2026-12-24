# Procedural building generator: research notes (modern, future, craft, grammars)

## Evidence status (read first)
- **No source was opened.** WebFetch failed (DNS) on five hosts: nyc.gov, woodworks.org, nature.com, structuremag.org, enr.com. The session's network rules block them; they need allowing in the network settings before pages can be read.
- `[n]` = from a **WebSearch excerpt/summary** that cited source n. Page not read; attribution of a figure to a particular URL in the same result set may be off. Verify before hard-coding.
- `PRIOR` = from memory, unverified. `DESIGN` = my proposed generator value or inference.
- Where an author or year was not shown, it is left out.

## Sources seen in search results (none opened)
1. ICC, Tall mass timber provisions (Building Safety Journal). https://www.iccsafe.org/building-safety-journal/bsj-technical/tall-mass-timber-provisions-represent-historic-new-building-code-requirements/ : types IV-A/B/C, 18 storeys.
2. Skyscraper Center (CTBUH), Ascent. https://www.skyscrapercenter.com/building/ascent/34292 : height, floors.
3. Boote & Lynes, 2020, Stone as a structural material pt 3, IStructE. https://www.istructe.org/journal/volumes/volume-98-(2020)/issue-8/post-tensioned-stone-structures/ : PT stone exists as practice.
4. Webb, Dezeen piece on stone beams. https://www.dezeen.com/?p=2030205 : PT stone beams, hybrid decks.
5. ICC-ES ESR-4652 (ICON wall system). https://icc-es.org/wp-content/uploads/report-directory/ESR-4652.pdf : bead and wall sizes.
6. TECLA (WASP/MCA) article. https://3dprintingindustry.com/news/tecla-wasp-and-mca-develop-3d-printed-homes-for-sustainable-living-163830/ : raw earth, cavity walls.
7. BIG, Oceanix Busan. https://big.dk/projects/oceanix-busan-4711 : total area.
8. EEA Climate-ADAPT, floating and amphibious housing. https://climate-adapt.eea.europa.eu/en/metadata/adaptation-options/floating-and-amphibious-housing : mooring piles.
9. WOHA Oasia Hotel Downtown (World-Architects). https://world-architects.com/en/projects/view/oasia-hotel-downtown : GnPR, height, species.
10. URA, LUSH 3.0 circular dc17-06. https://www.ura.gov.sg/Corporate/Guidelines/Circulars/dc17-06 : greenery rules.
11. Encyclopaedia Iranica, Bādgīr. https://iranicaonline.org/articles/badgir-traditional-structure-for-passive-air-conditioning : wind towers.
12. Coober Pedy (Wikipedia). https://www.wikipedia.org/wiki/Coober_Pedy : dugout temperature, roof cover.
13. Raman et al., 2014, Nature 515:540. https://web.stanford.edu/group/fan/publication/Raman_Nature_515_540_2014.pdf : daytime radiative cooling.
14. Ludwig et al., 2019, Living bridges using aerial roots of Ficus elastica, Sci. Rep. https://www.nature.com/articles/s41598-019-48652-w : secondary growth, inosculation.
15. Smithsonian, Living root bridges of India. https://www.smithsonianmag.com/science-nature/amazing-living-root-bridges-in-india-17077189/ : ~20 years.
16. baubüro in situ K.118 (TU Delft Circular Design Atlas). https://tudelft.nl/bk/circular-design-atlas/k118-kopfbau-halle-118 : reuse, savings.
17. ENR, Halley VI. https://enr.com/articles/7401-global-project-of-the-year-halley-vi-antarctic-research-station?page=2 : skis, modules.
18. StructureMag, Engineering habitats for the Moon and Mars. https://structuremag.org/?p=12389 : pressure load, regolith.
19. Architen, ETFE guide to design. https://www.architen.com/wp-content/uploads/2022/01/Architen-ETFE-System-Guide-to-Design-3.pdf : cushion pressure.
20. Super levee (Next City). https://nextcity.org/daily/entry/tokyo-is-building-enormous-super-levees-to-hold-back-its-river : levee form. Also MLIT https://www.mlit.go.jp/river/basic_info/english/river.html
21. Skyscraper Museum, Impact of 1916 zoning. https://skyscraper.org/skyline/impact-of-1916-zoning/ : 25% tower, five formulas.
22. Planetizen, 1916 height districts. https://www.planetizen.com/node/87611 : 1¼–2½ districts.
23. Weissenhofsiedlung. https://modernism-in-architecture.org/buildings/weissenhofsiedlung/ : frame, render, ribbon windows.
24. Barbican Living, hammered finish. https://www.barbicanliving.co.uk/barbican-story/construction/hammered-and-brushed-finish/ : pick-hammered concrete.
25. Copper Development Assoc., Curtain wall details. https://www.copper.org/applications/architecture/arch_dhb/arch-details/wall_cladding/curtainwall.php : Seagram.
26. Designing Buildings, Brick sizes. https://www.designingbuildings.co.uk/w/Brick_sizes : module.
27. Tatami sizes (search set incl. Engel, Measure and Construction of the Japanese House). https://wikiwand.com/en/articles/Tatami_mat
28. Girih tiles (Wikipedia; Lu & Steinhardt 2007). https://www.wikipedia.org/wiki/Girih_tiles
29. Semper four elements (essay). https://revistes.upc.edu/index.php/DCPapers/article/view/2772/29
30. Gallian, frieze and crystallographic groups. https://www.d.umn.edu/~jgallian/Chapter28.pdf
31. Wonka et al., 2003, Instant Architecture. https://www.cg.tuwien.ac.at/research/vr/instantarchitecture/instant_architecture.pdf : split grammars.
32. Müller, Wonka et al., 2006, Procedural Modeling of Buildings. https://course.ccs.neu.edu/cs5150f13/readings/muller_buildings.pdf : CGA shape.
33. Stiny & Mitchell, 1978, The Palladian grammar, EPB 5:5-18. https://users.metu.edu.tr/baykan/arch467/Readings/Stiny-Mitchell.pdf
34. Wu et al., 2014, Inverse procedural modeling of facade layouts. https://arxiv.org/pdf/1308.0419
35. Vanegas et al., 2010, Modelling the appearance and behaviour of urban spaces. https://www.cs.purdue.edu/cgvlab/www/resources/papers/Vanegas-CGF-2010-Modelling_the_Appearance_and_Behaviour_of_Urban_Spaces.pdf
36. Watson et al., 2008, Procedural urban modeling in practice. https://peterwonka.net/Publications/pdfs/2008.CGA.Watson.ProceduralModelingTutorial.pdf : weathering.
37. Burgage plot studies, PSAS. https://journals.socantscot.org/index.php/psas/article/download/9724/9691/9675 : plot modules.
38. TU Delft paper on demolition rates. https://repository.tudelft.nl/file/File_db121fb2-95db-4c24-9f8a-706acd24f435?preview=1
39. Urban Land Institute, Eight qualities of pedestrian design. https://urbanland.uli.org/infrastructure-transit/eight-qualities-of-pedestrian-and-transit-oriented-design : enclosure ratios.

---

## A. Modern

### White housing, 1920s–30s
- Frame carries loads, so wall is a thin rendered skin; flat roofs, ribbon windows, standard fittings. Weissenhof 1927: 21 buildings, ~60 dwellings; one module gives different opening sizes by position [23].
- DESIGN/PRIOR: storey 2.8–3.0 m; bay 3–5 m; window strip sill 0.9–1.0 m, head 2.1–2.4 m; steel frame sections 30–50 mm; parapet 0.2–0.5 m; coping 30–50 mm.
- Read: far = white prisms, horizontal slots, flat top; 10 m = pipe rails, thin canopies, pilotis, stair window; 1 m = render hairline cracks, drip stains under sills, rusted steel casements. Rich: continuous ribbons, roof garden, curved stair. Poor: punched windows painted to look like strips, repetition.

### Mid-century concrete
- Barbican: deep pick-hammered columns and external walls above podium; board-marked, bush-hammered and fair-faced finishes [24]. Towers 42–43 storeys, ~123 m [24 result set] (≈2.9 m/storey, DESIGN division).
- Unité: Modulor-derived plans; excerpts give a 4.19 m bay for Marseille and 3.66 m at Rezé, **weakly sourced**. PRIOR: Modulor 2.26 m ceiling, 1.83 m figure.
- PRIOR: sawn boards 100–200 mm wide, random end joints, 2–10 mm ridges at joints; tie-bolt holes on ~0.6–1.2 m grid; lift lines every storey.
- DESIGN: geometry at 10 m = lift lines and board direction changes; 1 m = grain normal map, tie holes, exposed aggregate on hammered ribs. Failure: spalling over rebar, black streaks below ledges. Poor version = smooth precast panels with mastic joints.

### Curtain-wall towers
- Seagram 1957: bronze mullions run uninterrupted, muntz spandrels hide slab and beam, expansion joints in mullions [25]. Lever House 93.6 m, 21 floors [25 result set] (≈4.4 m average incl. podium/plant).
- PRIOR: unitised module 1.2–1.8 m (Seagram ≈1.4 m); floor-to-floor 3.6–4.2 m office, 3.0–3.3 m residential; mullion face 50–75 mm, depth 120–250 mm; spandrel 0.9–1.4 m.
- Read: far = sky reflection, setbacks, crown; 10 m = spandrel/vision rhythm; 1 m = gaskets, pane tilt (±2–3 mrad distortion, DESIGN), open blinds. Randomise blinds and lights.

### Law shapes form
- New York 1916: street wall may rise to a multiple of street width (districts 1¼, 1½, 2, 2½), then set back; five formulas by district; a tower over ≤25% of lot has no height cap [21][22].
- PRIOR: setback slope is 1 ft back per 2, 2½, 3, 4, 5 ft of rise in districts 1, 1¼, 1½, 2, 2½. Result: wedding cake + slim tower. DESIGN: compute envelope from street width and lot, then quantise into 1–4 storey steps.
- Later: 1961 replaced this with floor-area ratio and towers with plazas (PRIOR); current text has sky-exposure planes, e.g. from 100 ft at 1.5:1 (excerpt of zoning text).
- Light: PRIOR UK 25°/45° rules and Japanese slant-plane and sunshine-shadow rules give chamfered tops.
- Singapore: LUSH requires replacement greenery; minimum GnPR 3/3.5/4 by plot ratio (≤1.4, 1.4–2.8, ≥2.8) and 40% softscape in strategic areas; figures differ between pages [10]. Form result: sky terraces, planters.

---

## B. Ten future-facing types

Format: numbers / recognition (far; 10 m; 1 m) / limit / rich vs poor.

### 1. Tall mass timber
- IBC 2021: IV-A up to 18 storeys, 270 ft (82 m), fully encapsulated; IV-B/C lower with more exposed wood [1]. Minimum CLT thickness in Type IV about 4 in (excerpt of WoodWorks slides). Ascent: 25 storeys, 86.6 m, concrete cores/podium hybrid [2].
- PRIOR: IV-B 12 storeys/180 ft, IV-C 9/85 ft; column grid 3×6 to 6×9 m; CLT 5/7-ply 140–245 mm spanning 4–7.5 m; glulam columns 0.4–0.7 m; CLT panels up to ~3.5×16 m.
- Far: slender, regular bays, concrete podium, often hidden wood; 10 m: balcony soffits and columns in wood, timber-hybrid cladding; 1 m: lamella stripes, end grain, concealed steel connectors, silvering where exposed to rain.
- Limit: fire, moisture, acoustic mass, lateral sway (light). Rich: exposed glulam diagrids, deep loggias. Poor: encapsulated box with fibre-cement cladding, looks like concrete.

### 2. Load-bearing / post-tensioned stone
- Practice: PT stone beams and stairs; beams similar in depth to steel/concrete for similar spans; hybrid stone–timber decks [3][4].
- PRIOR: block courses 0.3–0.6 m, pier 0.3–0.5 m square at 6–10 storeys (15 Clerkenwell Close), PT beam span/depth ≈15–20, joints 3–10 mm, tendons in cored holes with plate anchors.
- Far: exoskeleton grid, piers thinning upward, pale mass; 10 m: each block distinct, quarry drill marks, fossils; 1 m: mixed sawn, split and rough faces, anchor plates at beam ends.
- Limit: tension, variability, quarry supply, fire spalling. Rich: ashlar, curved voussoirs. Poor: rough random blocks, lime joints, timber floors.

### 3. 3D-printed earth and concrete
- ICON: bead 63.5 mm wide × 19–38 mm high; 3-bead wall ~305 mm nominal with insulated cavity; wall height 2.4–3.0 m [5]. TECLA: local raw earth + rice husk, cavity/truss infill, ~half hollow [6].
- PRIOR: TECLA ~12 mm layers, ~350 layers, two domes ≈60 m² total; concrete layer 5–40 mm.
- Far: rounded footprints, no corners sharper than ~bead radius, domes/undulating walls; 10 m: horizontal striation; 1 m: bulged beads, start/stop seam blob running vertically, slump irregularity.
- Limit: roofs (usually timber/steel added), reinforcement, overhang ≈ <30° from vertical (PRIOR), 1–2 storeys typical. Rich: variable-section textured walls. Poor: straight extruded walls, tin or timber roof, window boxes with lintels.
- DESIGN: stack polylines by layer height; vertical seam; lintel insert at openings.

### 4. Floating neighbourhoods
- IJburg-type: houses on concrete tubs held by vertical piles, rise and fall with water [8]. Codes often omit buoyancy and freeboard requirements (TU Delft thesis excerpt). Busan prototype: ~101,000 m² per BIG [7]; platform areas quoted 6,500–10,500 m² and also 30,000–37,000 m², unreconciled.
- PRIOR: tub draught 1.2–1.5 m, freeboard 0.3–0.6 m; steel pile Ø 0.3–0.6 m standing 2–3 m above water; gangway 1–1.2 m, slope ≤1:12; house ≤ 3 storeys, ~7×10 m.
- DESIGN: draught = mass/(1000 × plan area); e.g. 100 t on 70 m² = 1.43 m.
- Far: regular flat cluster, jetties, piles; 10 m: waterline stain, fenders, hinged gangway; 1 m: algae, cleats, flexible service hoses.
- Limit: waves, top weight, services. Rich: sheltered basin, glazed concrete-tub basements. Poor: drums/EPS pontoons, container or timber sheds, rope moorings.

### 5. Planted towers (wet tropics)
- Oasia Downtown: 190 m, GnPR 1,100%, 21 creeper species on mesh, ~1,800 planters, open sky terraces at levels 6, 12, 21, 27 [9].
- PRIOR: soil depth grass 0.15–0.3, shrub 0.5, tree 1–1.5 m; saturated soil ~1.6–1.9 t/m³; maintenance ledge ≥0.6 m.
- Far: red/green fuzzy prism with big voids; 10 m: mesh offset 0.3–0.6 m, planter lips; 1 m: drip lines, climber stems, patchy gaps.
- Limit: load, irrigation, wind at height, maintenance. Rich: deep voids, trees. Poor: balcony pots, opportunist creepers, streaks. DESIGN: coverage should vary by orientation and height, never uniform.

### 6. Extreme-heat desert
- Wind towers: typically 0.3–5 m above roof (excerpt), Dowlatabad Garden ≈33 m, octagonal [11]. Coober Pedy dugouts stay ~19–25 °C (sources vary), ~2.5 m minimum roof cover [12]. Matmata courtyards 6–10 m deep, 5–10 m wide (excerpt). Masdar streets 25 m spine, 14 m main, 8.5 m secondary (tour booklet). Daytime radiative cooling ~40 W/m² [13].
- PRIOR: alley H/W 2–4; earth walls 0.5–1 m; window/wall ratio <15%; albedo >0.8 roofs.
- Far: dense low mass, towers, parasol canopies, or only mounds and pit mouths; 10 m: deep reveals, projecting screens; 1 m: straw-flecked plaster, hand-rounded arrises, dust drifts.
- Limit: night cooling, dust, humidity, water. Rich: canopy + radiative panels + wind tower + courtyards. Poor: thick walls, cloth shades, or block boxes with air conditioners.

### 7. Living-tree construction
- Meghalaya: Ficus elastica aerial roots guided across; secondary thickening and fusion (inosculation) strengthen over time [14]; ~20 years to usable, centuries of life [15]. Baubotanik grafts many young plants onto temporary scaffold (PRIOR/[14]).
- PRIOR: bridge spans up to ~50 m; temperate willow/plane diameter growth ~5–20 mm/yr. No measured Ficus elongation rate found.
- Far: reads as a hedge or tree with straight floors; 10 m: regular crossing lattice of stems, steel decks; 1 m: swollen graft knots, bark engulfing bolts and straps.
- DESIGN: parameterise by age: diameter ∝ years, fusion nodes thicken first, props removed past threshold. Rich: steel-deck pavilion with irrigation. Poor: bamboo-guided bridge, stones for deck.

### 8. Reclaimed parts, design for disassembly
- K.118 Winterthur (2021): storeys added on brick hall from reused steel frame, windows, façade cladding (stone reused as floor tiles), radiators, sanitaryware; new recycled concrete only for some structural items; ~60% GHG and ~500 t primary material saved [16]. EPA/DfD guidance: standard modular parts, open spans, recorded materials (excerpt).
- Far: deliberately mismatched windows, external stair, colour blocks; 10 m: several window sizes on aligned heads, offcut cladding; 1 m: old bolt holes, paint ghosts, stamps, visible screws not glue.
- DESIGN: generate a finite inventory first, then fit openings to it; don't randomise freely. Rich: curated, colour-matched. Poor: pallets, mixed sheet metal, tyres on roof.

### 9. Polar stations
- Halley VI: 8 modules with flexible links; hydraulic legs ~4 m on skis 3.9 × 1.1 m; blue modules 19 × 9.5 m, central red 28 × 11.5 m; designed for −40 °C, 80 mph [17].
- Far: caterpillar train of coloured pods on stilts, long shadow, snow drift; 10 m: rounded aerofoil-like shells, stairs, exhaust plumes; 1 m: panel gaskets, rime on windward side, cold-bridge-free doors (fridge-type latches, PRIOR).
- Limit: snow accumulation, moving ice, season-bound logistics. Rich: jackable relocatable. Poor: containers on steel stilts or half-buried huts, fuel drums.

### 10. Moon and Mars
- Internal pressure up to ~2,090 psf (≈100 kPa) [18]; regolith shielding proposals 3–6 ft, some 3 m; it shields but does not balance pressure; inflatable inside printed regolith shell also proposed [18].
- DESIGN (thin-shell): cylinder hoop N = p·r (r = 3 m, p = 101 kPa → 303 kN/m); sphere N = p·r/2. At 70 kPa → 210 / 105 kN/m. Regolith weight at 1,600 kg/m³ and 1.62 m/s² is 2.6 kPa per metre: ~39 m would be needed to balance 101 kPa (density is PRIOR).
- Far: low mounds, a few hatches, radiators, solar masts; 10 m: stacked bags or printed ribs, round airlock; 1 m: granular sintered layers, footprints, dust on seals.
- Limit: pressure, dust, radiation, imported mass. Shapes must be spheres, domes, cylinders, tori. Rich: large printed vault over inflatables. Poor: buried metal cans, bulldozed spoil.

### 11. Tensile and pneumatic membranes
- ETFE cushions: inflated ~250–300 Pa, rise/span ≈0.1, one span limited to a few metres, lose pressure 3–6 h after power failure, replaceable [19]; foil 0.2 mm (excerpt of Chinese study).
- PRIOR: PTFE-glass fabric life 25–30+ yr, PVC-polyester 10–20; tensile spans 20–50 m between supports; anticlastic surfaces, masts, edge cables with scalloped catenary.
- Far: white peaks or quilted bubbles; 10 m: clamp extrusions, air hoses, cable fittings; 1 m: welded seams every 1.5–3 m, bird wire, wrinkles.
- Limit: fire, tear, ponding, acoustics, thermal. Rich: cushion envelope with printed frit. Poor: PVC tarps, patched, sagging.

### 12. Inhabited sea walls and dykes
- Japanese super levee: fill behind a conventional dyke, width ≈30× height (10 m → ~300 m), built over with towers and parks [20].
- PRIOR: dyke slopes 1:3 to 1:6, crest 4–10 m; Dutch multifunctional examples Dakpark Rotterdam (dyke + shops + roof park, ~1 km × 85 m), Katwijk dune-covered parking and dyke; floodproof ground floor 1–2 m of solid wall with flood shutters.
- Far: long continuous ridge, buildings on a shelf; 10 m: revetment, stairs, outfalls; 1 m: basalt columns, lichen, stoplog slots.
- Limit: land take, settlement, cannot pierce the core. Rich: super levee park. Poor: houses perched on a concrete wall, sandbags.

---

## C. Ornament from craft

**Rule:** generate from the unit and its joining constraint; the pattern follows. Symmetry along a band = one of 7 frieze groups; over a field = one of 17 wallpaper groups [30]; colour changes reduce or alter symmetry (Washburn & Crowe treat colour symmetry) [30].

- **Brick.** 215 × 102.5 × 65 mm, 10 mm joint; co-ordinating 225 × 112.5 × 75 [26]; four courses = 300 mm (DESIGN). Flemish: header and stretcher alternate, headers centred over stretchers; colouring headers gives the classic diaper [26]. PRIOR: English = alternate header and stretcher courses; quarter-brick offset needs a queen closer at corners; polychrome = bands every n courses, diapers on 45° lattices, arches in contrasting voussoirs; projecting courses (dogtooth, dentil) step ¼ brick. Constraint: all figures quantised to half-brick × course, so diagonals step 112.5 per 75 (≈34°).
- **Joinery and lattice (wood).** Tatami module: 1,910×955 (Kyoto) or 1,820×910 mm; doors and screens derive from it [27]. PRIOR: kumiko strips ~3–10 mm, half-lapped on square or triangular grids, infills (asanoha) snapped in by angle cuts; so groups p4m, p6m. Timber frames: posts at 1–2 ken, braces only where needed.
- **Mashrabiya.** Turned members assembled without glue; dense fine grid at one level, open coarse grid above or below [excerpt set; museum pages]. PRIOR: bead-and-dowel pitch 30–80 mm.
- **Weaving and mats.** PRIOR: draw as a binary over/under matrix: plain 1/1, twill 2/2 (diagonal ribs, shift 1 per row), basket 2/2 blocks, herringbone = mirrored twill. Floats longer than ~4 strands snag, so repeat figures are bounded. The same matrix drives brick basketweave and tile.
- **Semper.** Four elements: hearth, roof, enclosure, mound; wall originates in woven enclosure, and the dressing (Bekleidung) is separable from the load-bearing core [29]. DESIGN: treat cladding as a separate textile layer that keeps joint patterns of an earlier technique.
- **Cast iron.** Haughwout repeats one motif 92 times; ~250 cast-iron buildings in New York (excerpts). PRIOR: bays 1.5–2.5 m, storey 3.5–5 m, column Ø 0.15–0.3 m, bolted catalogue parts, mould draft means no undercuts, paint layers soften detail. Pattern: strict translation + mirror per bay (frieze pm11/pmm2 per band).
- **Cut-tile mosaic (zellij).** Pieces hand-chiselled from glazed tile [excerpt, zellij page]. PRIOR: hasba unit of ~1–2 cm drives star sizes; 8-, 16-, 24-fold rosettes on square grids; pieces laid face down; band borders (frieze) around field (wallpaper).
- **Girih / polygons-in-contact.** Five tiles; strap lines shown, tile edges hidden [28]; Hankin 1925 "polygons in contact", later Bonner; Lu & Steinhardt 2007 quasicrystal reading is contested on priority [28]. Algorithm (PRIOR, Kaplan 2005): tile plane with polygons; at each edge midpoint emit two rays at contact angle θ to the edge (mirrored); extend until they meet the neighbour ray; delete tiling; thicken lines; alternate over/under at crossings (two-colourable arrangement makes this consistent). Tiles: decagon, pentagon, hexagon, bowtie, rhombus; all edges equal; angles multiples of 36°; θ = 54° for girih set.

---

## D. Grammars, facades, streets

### Grammars
- Palladian grammar: parametric shape grammar for villa **plans** (Malcontenta worked example), facades not covered [33]. PRIOR stages: grid, walls, rooms, portico, windows.
- Split grammars: restricted grammar splitting shapes into shapes, with attribute control, so automatic derivation stays controllable; L-systems suit growth, not buildings [31].
- CGA shape: mass model first, then split/repeat/component split; handles context between volumes that plain split rules cannot [32]. PRIOR syntax: `split(y){4: Ground | {~3.2: Floor}*}`, `comp(f)`, snap lines, occlusion queries.
- Inverse: facade layout as smallest-grammar problem [34]; segmented facade to program with transformer (FaçAID, arXiv 2406.01829).

### Why procedural cities look fake; fixes
- Seen: rule authoring is hard, variation lacking, local edits cause global change (TCD thesis excerpt); weathering often missing [36]; materials under-modelled; visual and urban-behaviour models developed separately [35].
- Fixes (DESIGN):
  1. Vary by cause, not noise: plot → era → owner wealth → renovation history.
  2. Parameters correlate within a building; neighbours share a cornice height loosely (±0.3 m).
  3. Irregular plots with party walls; no identical footprints.
  4. Layered time: replaced windows, extensions, infilled doors, ghost gables.
  5. Ground floors differ from upper; corners get special rules.
  6. Asymmetries: drainpipes, meters, one blind drawn.
  7. Weathering from geometry: runoff under sills, splash zone 0.3–0.6 m, moss on north faces.
  8. Streets bend slightly; views terminate.

### Streets
- Burgage plots: whole or fractional perch units (perch 5.03 m PRIOR). Burford 1½ then 3 perches; Salisbury 1225 plots 3×7 perches (≈15×35 m); Elgin unit width 8.1 m, quarter divisions; boundaries persist for centuries, even a millennium [37]. DESIGN: widths = base unit × {¼, ½, ¾, 1, 1½, 2 (amalgamated)}; depth 30–100 m with rear outbuildings.
- Enclosure: height:width 1:2 strong (trees desirable), 1:3 moderate; Jacobs cited as at least 1:2; designers range 3:2 to 1:6 [39]. PRIOR: medieval lanes 1:1 to 3:1.
- Renewal: demolition 0.05–0.2%/yr of dwellings (NL up to 0.28% in 2007), newbuild ~1%/yr [38]. Implied lifetimes of centuries; facades change far faster: PRIOR Brand's layers: skin ~20 yr, services 7–15, shopfronts 5–10, structure 50–300. DESIGN: simulate 1% new/yr, 0.1% demolished, façade refit 5%/yr; new buildings inherit plot lines.
- Old lines kept (PRIOR): Roman grids, amphitheatre ovals (Lucca), filled moats → ring streets, buried rivers → curving lanes, rail beds → linear parks; new towers inherit merged odd plots.
- Signs of use (PRIOR): worn step centres, handrail polish, desire paths, bins, meters, cables, satellite dishes, AC drips, repaint patches at hand height, bikes, plants at doors, gutter stains, shutters at different angles.

## Gaps to verify
Stone sizes and spans; 3D-print overhang; floating draught/freeboard; mass-timber grid and CLT spans; Ficus growth rate; curtain-wall modules; board widths; kumiko, zellij, weaving, cast-iron dimensions; 1916 setback ratios (primary PDF blocked); Semper and Kaplan primary texts.
